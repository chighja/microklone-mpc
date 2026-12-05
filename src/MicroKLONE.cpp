// MicroKLONE.cpp - a compact 4-voice virtual-analog / digital-wave synth for the MPC, by BIG1990 (original design).
//
// SPDX-License-Identifier: MIT
//
// Per voice:  OSC1 (saw / square / triangle / sine / vox / organ / e.piano / bell / digital / noise, with a Ctrl knob)
//             + OSC2 (saw / square / triangle; off / ring / sync / ring+sync) + noise
//             -> multimode filter (LP24, LP12, BP12, HP12) -> distortion -> amp.
//             EG1 = filter, EG2 = amp, two LFOs, four virtual patches (source -> destination).
// Voice modes: Poly (16), Mono (1, last-note priority) and Unison (4 stacked). Arpeggiator with latch.
// Master: Volume -> soft clip -> EQ -> Phaser -> Chorus -> Delay (fx_chain.h).
// Programs: six banks of programs; CC0 selects the bank, then Program Change or CC 3 selects the program in it.
//
// Everything on the audio thread is allocation free.

#include <cstring>
#include <cmath>
#include "mpc_plugin.h"
#include "dsp/math.h"
#include "dsp/adsr.h"
#include "dsp/smoother.h"
#include "dsp/midi_cc.h"
#include "dsp/noise.h"
#include "dsp/tempo.h"
#include "fx_chain.h"

using namespace mpc::dsp;

namespace {

constexpr int kPresetCC = 3;
#include "banks.inc"

// ---- band-limited digital wave tables (5 families x 4 shapes x 4 mip levels) -----------------------------
constexpr int kTabN = 1024;
constexpr int kFam = 5, kShapes = 4, kMips = 4;
static float g_tab[kFam][kShapes][kMips][kTabN + 1];
static const int kMipHarm[kMips] = {64, 20, 6, 2};

static float harmWeight(int fam, int shape, int h)
{
    const float fh = (float)h;
    switch (fam)
    {
        case 0: // vox: glottal source shaped by two formants (reference pitch 130 Hz)
        {
            static const float F[4][2] = {{700, 1200}, {500, 900}, {320, 800}, {300, 2300}};
            const float f = 130.0f * fh;
            const float a = std::exp(-((f - F[shape][0]) * (f - F[shape][0])) / (2.0f * 110.0f * 110.0f));
            const float b = std::exp(-((f - F[shape][1]) * (f - F[shape][1])) / (2.0f * 180.0f * 180.0f)) * 0.6f;
            return (a + b + 0.03f) / fh;
        }
        case 1: // organ: drawbar-like sets
        {
            static const float D[4][9] = {{1, 1, 0.8f, 0.6f, 0, 0, 0, 0, 0}, {1, 0.2f, 1, 0, 0.8f, 0, 0.5f, 0, 0.3f},
                                          {1, 0, 0, 0, 0, 0, 0, 0, 0}, {1, 1, 1, 1, 1, 0.8f, 0.8f, 0.6f, 0.6f}};
            return h <= 9 ? D[shape][h - 1] : 0.0f;
        }
        case 2: // e.piano / tine: strong fundamental, bark on a couple of partials
        {
            static const float P[4] = {2.0f, 1.2f, 2.6f, 1.6f};
            const float bump = (h == 7 + shape) ? 0.5f : 0.0f;
            return (std::pow(fh, -P[shape]) * (h == 1 ? 1.0f : 1.4f)) + bump / fh;
        }
        case 3: // bell: sparse, slightly "inharmonic-ish" partial sets
        {
            static const int S[4][8] = {{1, 2, 3, 5, 7, 9, 11, 14}, {1, 3, 4, 6, 8, 11, 13, 17}, {1, 2, 4, 5, 8, 10, 15, 19}, {2, 3, 5, 6, 9, 12, 16, 21}};
            for (int i = 0; i < 8; ++i) if (S[shape][i] == h) return 1.0f / (1.0f + 0.35f * (float)i);
            return 0.0f;
        }
        default: // digital: odd-heavy, alternating, odd-only, hashed spectrum
        {
            if (shape == 0) return (h & 1) ? 1.0f / fh : 0.5f / fh;
            if (shape == 1) return ((h & 1) ? 1.0f : -1.0f) / std::sqrt(fh);
            if (shape == 2) return (h & 1) && h < 16 ? 1.0f : 0.0f;
            const unsigned x = (unsigned)h * 2654435761u; return (float)((x >> 24) & 255) / 255.0f / std::sqrt(fh);
        }
    }
}

static void buildTables()
{
    static bool built = false;
    if (built) return;
    built = true;
    for (int f = 0; f < kFam; ++f)
        for (int s = 0; s < kShapes; ++s)
            for (int m = 0; m < kMips; ++m)
            {
                float peak = 1.0e-6f;
                for (int i = 0; i < kTabN; ++i)
                {
                    double acc = 0.0;
                    for (int h = 1; h <= kMipHarm[m]; ++h)
                    {
                        const float w = harmWeight(f, s, h);
                        if (w != 0.0f) acc += (double)w * std::sin(2.0 * 3.14159265358979 * (double)(h * i) / (double)kTabN);
                    }
                    g_tab[f][s][m][i] = (float)acc; peak = std::max(peak, std::fabs((float)acc));
                }
                // normalise every mip of a shape by the same (mip 0) peak so levels stay matched
                if (m == 0) { for (int mm = 0; mm < kMips; ++mm) (void)mm; }
                const float k = 0.9f / peak;
                for (int i = 0; i < kTabN; ++i) g_tab[f][s][m][i] *= k;
                g_tab[f][s][m][kTabN] = g_tab[f][s][m][0];
            }
}

// 4-pole ZDF ladder low-pass.
class Ladder
{
public:
    void setSampleRate(double sr) { sr_ = (float)sr; }
    void reset() { s_[0] = s_[1] = s_[2] = s_[3] = 0.0f; }
    void set(float hz, float res01)
    {
        hz = clamp(hz, 20.0f, sr_ * 0.45f);
        const float g = std::tan(kPi * hz / sr_);
        G_ = g / (1.0f + g); b_ = 1.0f - G_;
        G2_ = G_ * G_; G3_ = G2_ * G_; G4_ = G2_ * G2_;
        k_ = clamp(res01, 0.0f, 1.0f) * 4.1f;
        invDen_ = 1.0f / (1.0f + k_ * G4_);
        comp_ = 1.0f + 0.25f * k_;
    }
    float process(float x)
    {
        const float S = b_ * (G3_ * s_[0] + G2_ * s_[1] + G_ * s_[2] + s_[3]);
        const float y4lin = (G4_ * x + S) * invDen_;
        const float u = fastTanh(x - k_ * y4lin);
        const float v1 = (u - s_[0]) * G_;  const float y1 = v1 + s_[0]; s_[0] = y1 + v1;
        const float v2 = (y1 - s_[1]) * G_; const float y2 = v2 + s_[1]; s_[1] = y2 + v2;
        const float v3 = (y2 - s_[2]) * G_; const float y3 = v3 + s_[2]; s_[2] = y3 + v3;
        const float v4 = (y3 - s_[3]) * G_; const float y4 = v4 + s_[3]; s_[3] = y4 + v4;
        return y4 * comp_;
    }
private:
    float sr_ = 44100.0f, s_[4] = {0, 0, 0, 0};
    float G_ = 0.1f, b_ = 0.9f, G2_ = 0.01f, G3_ = 0.001f, G4_ = 0.0001f, k_ = 0.0f, invDen_ = 1.0f, comp_ = 1.0f;
};

// 2-pole TPT state-variable filter: low-pass, band-pass or high-pass.
class Svf2
{
public:
    void reset() { ic1_ = ic2_ = 0.0f; }
    void set(float hz, float res01, float sr)
    {
        hz = clamp(hz, 20.0f, sr * 0.45f);
        const float g = std::tan(kPi * hz / sr);
        k_ = 1.0f / (0.6f + clamp(res01, 0.0f, 1.0f) * 9.0f);
        a1_ = 1.0f / (1.0f + g * (g + k_)); a2_ = g * a1_; a3_ = g * a2_;
    }
    float process(float x, int mode) // 0 LP, 1 BP, 2 HP
    {
        const float v3 = x - ic2_;
        const float v1 = a1_ * ic1_ + a2_ * v3;
        const float v2 = ic2_ + a2_ * ic1_ + a3_ * v3;
        ic1_ = flushDenormal(2.0f * v1 - ic1_); ic2_ = flushDenormal(2.0f * v2 - ic2_);
        if (mode == 0) return v2;
        if (mode == 1) return v1 * k_ * 1.6f;
        return x - k_ * v1 - v2;
    }
private:
    float ic1_ = 0, ic2_ = 0, a1_ = 0.1f, a2_ = 0.1f, a3_ = 0.01f, k_ = 1.0f;
};

// PolyBLEP oscillator used for OSC2 (and its phase drives hard sync).
struct Osc
{
    float ph = 0.0f;
    static float blep(float t, float dt)
    {
        if (t < dt) { t /= dt; return t + t - t * t - 1.0f; }
        if (t > 1.0f - dt) { t = (t - 1.0f) / dt; return t * t + t + t + 1.0f; }
        return 0.0f;
    }
    // wave: 0 saw, 1 square, 2 triangle
    float tick(float dt, int wave, bool& wrapped, float& frac)
    {
        dt = clamp(dt, 1.0e-5f, 0.45f);
        float y;
        if (wave == 0) y = 2.0f * ph - 1.0f - blep(ph, dt);
        else if (wave == 1)
        {
            float t2 = ph - 0.5f; if (t2 < 0.0f) t2 += 1.0f;
            y = (ph < 0.5f ? 1.0f : -1.0f) + blep(ph, dt) - blep(t2, dt);
        }
        else y = 4.0f * std::fabs(ph - 0.5f) - 1.0f;
        ph += dt; wrapped = false; frac = 0.0f;
        if (ph >= 1.0f) { ph -= 1.0f; wrapped = true; frac = ph / dt; }
        return y;
    }
};

// Glide knob is 0..10; time grows roughly with the square of the knob (4 is about 0.2 s, 10 about 1.5 s).
static inline float glideKnobToMs(float g) { return g <= 0.0f ? 0.0f : 1500.0f * std::pow(g * 0.1f, 2.2f); }

} // namespace

class MicroKLONE : public mpc::Plugin
{
public:
    // [P] Parameter order is permanent (host automation uses the index).
    enum Params
    {
        kVolume, kMode, kGlide, kTrigger, kDetune, kSpread, kBendRange, kDrift,
        kO1Wave, kO1Ctrl, kO1Oct,
        kO2Wave, kO2Mod, kO2Semi, kO2Tune,
        kO1Level, kO2Level, kNoise,
        kFType, kCutoff, kReso, kEg1Int, kKeyTrack,
        kDistortion, kVelSens,
        kE1A, kE1D, kE1S, kE1R, kE2A, kE2D, kE2S, kE2R,
        kL1Shape, kL1Rate, kL1KeySync, kL1TempoSync, kL1Div,
        kL2Shape, kL2Rate, kL2KeySync,
        kWheelVib,
        kP1Src, kP1Dest, kP1Amt, kP2Src, kP2Dest, kP2Amt, kP3Src, kP3Dest, kP3Amt, kP4Src, kP4Dest, kP4Amt,
        kArpOn, kArpType, kArpRange, kArpRes, kArpGate, kArpSwing, kArpLatch,
        kFx,
        kEqOn = kFx, kEqLowFreq, kEqLowGain, kEqMidFreq, kEqMidQ, kEqMidGain, kEqHighFreq, kEqHighGain, kEqOutput,
        kPhOn, kPhRate, kPhDepth, kPhCenter, kPhFeedback, kPhStages, kPhMix,
        kChOn, kChSpeed, kChDepth, kChSpread, kChIntensity, kChMix,
        kDlOn, kDlTime, kDlSync, kDlDiv, kDlRatio, kDlHpf, kDlWidth, kDlFeedback, kDlDamp, kDlReso, kDlResoFreq, kDlMix,
        // v1.1.0 additions (appended: order is permanent)
        kFlOn, kFlRate, kFlDepth, kFlDelay, kFlFeedback, kFlSpread, kFlMix,
        kRvOn, kRvType, kRvSize, kRvDecay, kRvPreDelay, kRvDamp, kRvShimmer, kRvShimPitch, kRvMix,
        // v1.2.0: single Mod FX slot (one of Chorus / Phaser / Flanger at a time)
        kMfType, kMfRate, kMfDepth, kMfFeedback, kMfMix, kMfSpread, kMfTone, kMfStages,
        kNumParams
    };

    static mpc::PluginInfo makeInfo()
    {
        mpc::PluginInfo i;
        i.name = "MicroKLONE";
        i.vendor = "BIG1990";
        i.uniqueId = MPC_FOURCC('B', 'm', 'K', 'L');   // must match "uid" in plugin.json
        i.version = 1000;
        i.isInstrument = true;
        i.numInputs = 0;
        i.numOutputs = 2;
        return i;
    }

    MicroKLONE() : mpc::Plugin(makeInfo())
    {
        using namespace mpc;
        buildTables();
        const std::vector<std::string> srcs = {"EG1", "EG2", "LFO1", "LFO2", "Velocity", "Pitch Bend", "Mod Wheel", "Key Track"};
        const std::vector<std::string> dsts = {"Pitch", "Osc2 Pitch", "Osc1 Ctrl", "Noise", "Cutoff", "Amp", "Pan", "LFO2 Freq"};

        addParam(floatParam ("vol",     "Volume",       -40.0f, 6.0f, -3.0f, "dB", 1));    // param 0: master volume
        addParam(choiceParam("mode",    "Mode",         {"Poly", "Mono", "Unison"}, 0));
        addParam(floatParam ("glide",   "Glide",        0.0f, 10.0f, 0.0f, "", 1));
        addParam(choiceParam("trig",    "Trigger",      {"Multi", "Single"}, 0));
        addParam(floatParam ("detune",  "Unison Detune",0.0f, 50.0f, 12.0f, "ct", 0));
        addParam(floatParam ("spread",  "Stereo Spread",0.0f, 100.0f, 50.0f, "%", 0));
        addParam(intParam   ("bend",    "Bend Range",   0, 12, 2, "st"));
        addParam(floatParam ("drift",   "Analog Drift", 0.0f, 100.0f, 30.0f, "%", 0));
        addParam(choiceParam("o1wave",  "Osc1 Wave",    {"Saw", "Square", "Triangle", "Sine", "Vox", "Organ", "E.Piano", "Bell", "Digital", "Noise"}, 0));
        addParam(floatParam ("o1ctrl",  "Osc1 Ctrl",    0.0f, 100.0f, 50.0f, "%", 0));
        addParam(intParam   ("o1oct",   "Osc1 Octave",  -2, 2, 0, "oct"));
        addParam(choiceParam("o2wave",  "Osc2 Wave",    {"Saw", "Square", "Triangle"}, 0));
        addParam(choiceParam("o2mod",   "Osc2 Mod",     {"Off", "Ring", "Sync", "Ring+Sync"}, 0));
        addParam(intParam   ("o2semi",  "Osc2 Semi",    -24, 24, 0, "st"));
        addParam(floatParam ("o2tune",  "Osc2 Tune",    -50.0f, 50.0f, 0.0f, "ct", 0));
        addParam(floatParam ("o1lvl",   "Osc1 Level",   0.0f, 100.0f, 100.0f, "%", 0));
        addParam(floatParam ("o2lvl",   "Osc2 Level",   0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("noise",   "Noise Level",  0.0f, 100.0f, 0.0f, "%", 0));
        addParam(choiceParam("ftype",   "Filter Type",  {"LP24", "LP12", "BP12", "HP12"}, 0));
        addParam(logParam   ("cutoff",  "Cutoff",       20.0f, 18000.0f, 3000.0f, "Hz", 0));
        addParam(floatParam ("reso",    "Resonance",    0.0f, 100.0f, 20.0f, "%", 0));
        addParam(floatParam ("eg1int",  "EG1 Intensity",-100.0f, 100.0f, 30.0f, "%", 0));
        addParam(floatParam ("keytrk",  "Key Track",    -100.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam ("dist",    "Distortion",   0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("velsens", "Velocity",     0.0f, 100.0f, 40.0f, "%", 0));
        addParam(logParam   ("e1a",     "EG1 Attack",   1.0f, 5000.0f, 5.0f, "ms", 0));
        addParam(logParam   ("e1d",     "EG1 Decay",    1.0f, 5000.0f, 400.0f, "ms", 0));
        addParam(floatParam ("e1s",     "EG1 Sustain",  0.0f, 100.0f, 30.0f, "%", 0));
        addParam(logParam   ("e1r",     "EG1 Release",  1.0f, 5000.0f, 300.0f, "ms", 0));
        addParam(logParam   ("e2a",     "EG2 Attack",   1.0f, 5000.0f, 3.0f, "ms", 0));
        addParam(logParam   ("e2d",     "EG2 Decay",    1.0f, 5000.0f, 300.0f, "ms", 0));
        addParam(floatParam ("e2s",     "EG2 Sustain",  0.0f, 100.0f, 80.0f, "%", 0));
        addParam(logParam   ("e2r",     "EG2 Release",  1.0f, 5000.0f, 250.0f, "ms", 0));
        addParam(choiceParam("l1shp",   "LFO1 Shape",   {"Saw", "Square", "Triangle", "S&H"}, 2));
        addParam(logParam   ("l1rate",  "LFO1 Rate",    0.05f, 40.0f, 5.0f, "Hz", 2));
        addParam(boolParam  ("l1key",   "LFO1 Key Sync",false));
        addParam(boolParam  ("l1tmp",   "LFO1 Tempo Sync", false));
        addParam(choiceParam("l1div",   "LFO1 Division", divisionNames(), kDivisionEighth));
        addParam(choiceParam("l2shp",   "LFO2 Shape",   {"Saw", "Square", "Sine", "S&H"}, 2));
        addParam(logParam   ("l2rate",  "LFO2 Rate",    0.05f, 40.0f, 3.0f, "Hz", 2));
        addParam(boolParam  ("l2key",   "LFO2 Key Sync",false));
        addParam(floatParam ("whlvib",  "Wheel Vibrato",0.0f, 100.0f, 40.0f, "%", 0));
        for (int p = 1; p <= 4; ++p)
        {
            const std::string n = "Patch" + std::to_string(p);
            const std::string id = "p" + std::to_string(p);
            addParam(choiceParam((id + "src").c_str(), (n + " Source").c_str(), srcs, 2));
            addParam(choiceParam((id + "dst").c_str(), (n + " Dest").c_str(), dsts, 0));
            addParam(floatParam ((id + "amt").c_str(), (n + " Amount").c_str(), -100.0f, 100.0f, 0.0f, "%", 0));
        }
        addParam(boolParam  ("arpon",   "Arp On",       false));
        addParam(choiceParam("arptyp",  "Arp Type",     {"Up", "Down", "Alt1", "Alt2", "Random", "Trigger"}, 0));
        addParam(intParam   ("arprng",  "Arp Range",    1, 4, 1, "oct"));
        addParam(choiceParam("arpres",  "Arp Resolution", divisionNames(), kDivisionSixteenth));
        addParam(floatParam ("arpgate", "Arp Gate",     1.0f, 100.0f, 70.0f, "%", 0));
        addParam(floatParam ("arpswg",  "Arp Swing",    0.0f, 50.0f, 0.0f, "%", 0));
        addParam(boolParam  ("arplat",  "Arp Latch",    false));

        addParam(boolParam ("eqon",   "EQ On",          false));
        addParam(logParam  ("eqlf",   "EQ Low Freq",    20.0f, 1000.0f, 200.0f, "Hz", 0));
        addParam(floatParam("eqlg",   "EQ Low Gain",    -15.0f, 15.0f, 0.0f, "dB", 1));
        addParam(logParam  ("eqmf",   "EQ Mid Freq",    40.0f, 16000.0f, 1000.0f, "Hz", 0));
        addParam(logParam  ("eqmq",   "EQ Mid Q",       0.5f, 10.0f, 1.0f, "", 2));
        addParam(floatParam("eqmg",   "EQ Mid Gain",    -15.0f, 15.0f, 0.0f, "dB", 1));
        addParam(logParam  ("eqhf",   "EQ High Freq",   2000.0f, 20000.0f, 6000.0f, "Hz", 0));
        addParam(floatParam("eqhg",   "EQ High Gain",   -15.0f, 15.0f, 0.0f, "dB", 1));
        addParam(floatParam("eqout",  "EQ Output",      -20.0f, 20.0f, 0.0f, "dB", 1));
        addParam(boolParam ("phon",   "Phaser On",      false));
        addParam(logParam  ("phrate", "Phaser Rate",    0.05f, 5.0f, 0.5f, "Hz", 2));
        addParam(floatParam("phdep",  "Phaser Depth",   0.0f, 100.0f, 70.0f, "%", 0));
        addParam(logParam  ("phctr",  "Phaser Center",  100.0f, 5000.0f, 800.0f, "Hz", 0));
        addParam(floatParam("phfb",   "Phaser Feedback",-90.0f, 90.0f, 40.0f, "%", 0));
        addParam(choiceParam("phstg", "Phaser Stages",  {"2", "4", "6", "8", "12"}, 1));
        addParam(floatParam("phmix",  "Phaser Mix",     0.0f, 100.0f, 50.0f, "%", 0));
        addParam(boolParam ("chon",   "Chorus On",      false));
        addParam(logParam  ("chspd",  "Chorus Speed",   0.1f, 1.0f, 0.4f, "Hz", 2));
        addParam(floatParam("chdep",  "Chorus Depth",   0.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam("chspr",  "Chorus Spread",  0.0f, 100.0f, 60.0f, "%", 0));
        addParam(floatParam("chint",  "Chorus Intensity", 0.0f, 100.0f, 35.0f, "%", 0));
        addParam(floatParam("chmix",  "Chorus Mix",     0.0f, 100.0f, 50.0f, "%", 0));
        addParam(boolParam ("dlon",   "Delay On",       false));
        addParam(logParam  ("dltime", "Delay Time",     1.0f, 2000.0f, 350.0f, "ms", 0));
        addParam(boolParam ("dlsync", "Delay Sync",     false));
        addParam(choiceParam("dldiv", "Delay Division", divisionNames(), kDivisionEighth));
        addParam(floatParam("dlratio","Delay Ratio",    -50.0f, 50.0f, 0.0f, "%", 0));
        addParam(logParam  ("dlhpf",  "Delay HPF",      20.0f, 1000.0f, 100.0f, "Hz", 0));
        addParam(floatParam("dlwid",  "Delay Width",    0.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam("dlfb",   "Delay Feedback", 0.0f, 100.0f, 35.0f, "%", 0));
        addParam(logParam  ("dldamp", "Delay Damp",     1000.0f, 20000.0f, 8000.0f, "Hz", 0));
        addParam(floatParam("dlreso", "Delay Reso",     0.0f, 100.0f, 0.0f, "%", 0));
        addParam(logParam  ("dlrf",   "Delay Reso Freq",100.0f, 10000.0f, 1000.0f, "Hz", 0));
        addParam(floatParam("dlmix",  "Delay Mix",      0.0f, 100.0f, 30.0f, "%", 0));

        addParam(boolParam ("flon",   "Flanger On",     false));
        addParam(logParam  ("flrate", "Flanger Rate",   0.05f, 5.0f, 0.25f, "Hz", 2));
        addParam(floatParam("fldep",  "Flanger Depth",  0.0f, 100.0f, 70.0f, "%", 0));
        addParam(logParam  ("fldly",  "Flanger Delay",  0.2f, 10.0f, 3.0f, "ms", 1));
        addParam(floatParam("flfb",   "Flanger Feedback",-95.0f, 95.0f, 50.0f, "%", 0));
        addParam(floatParam("flspr",  "Flanger Spread", 0.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam("flmix",  "Flanger Mix",    0.0f, 100.0f, 50.0f, "%", 0));
        addParam(boolParam ("rvon",   "Reverb On",      false));
        addParam(choiceParam("rvtype","Reverb Type",    {"Room", "Hall", "Plate", "Shimmer"}, 1));
        addParam(floatParam("rvsize", "Reverb Size",    0.0f, 100.0f, 60.0f, "%", 0));
        addParam(logParam  ("rvdec",  "Reverb Decay",   0.2f, 20.0f, 2.5f, "s", 1));
        addParam(floatParam("rvpre",  "Reverb Pre-Delay", 0.0f, 250.0f, 15.0f, "ms", 0));
        addParam(logParam  ("rvdamp", "Reverb Damp",    1000.0f, 16000.0f, 6000.0f, "Hz", 0));
        addParam(floatParam("rvshim", "Shimmer Amount", 0.0f, 100.0f, 50.0f, "%", 0));
        addParam(choiceParam("rvshp", "Shimmer Pitch",  {"+12 st", "+7 st", "+19 st", "+24 st"}, 0));
        addParam(floatParam("rvmix",  "Reverb Mix",     0.0f, 100.0f, 30.0f, "%", 0));

        // Mod FX slot: when Type is not Off it drives Chorus, Phaser or Flanger (only one runs) and the
        // individual Chorus/Phaser/Flanger On switches are ignored. Type Off = the 1.0/1.1 behaviour.
        addParam(choiceParam("mftype", "Mod FX Type",   {"Off", "Chorus", "Phaser", "Flanger"}, 0));
        addParam(logParam   ("mfrate", "Mod FX Rate",   0.05f, 5.0f, 0.5f, "Hz", 2));
        addParam(floatParam ("mfdep",  "Mod FX Depth",  0.0f, 100.0f, 60.0f, "%", 0));
        addParam(floatParam ("mffb",   "Mod FX Feedback", -90.0f, 90.0f, 40.0f, "%", 0));
        addParam(floatParam ("mfmix",  "Mod FX Mix",    0.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam ("mfspr",  "Mod FX Spread", 0.0f, 100.0f, 60.0f, "%", 0));
        addParam(floatParam ("mftone", "Mod FX Tone",   0.0f, 100.0f, 55.0f, "%", 0));
        addParam(choiceParam("mfstg",  "Mod FX Stages", {"2", "4", "6", "8", "12"}, 1));

        if (numParams() != kNumParams) mpc::log("MicroKLONE: parameter count mismatch (%d vs %d)", numParams(), (int)kNumParams);

        auto program = [this](const char* name, std::initializer_list<std::pair<int, float>> overrides)
        {
            std::vector<float> v((size_t)numParams());
            for (int i = 0; i < numParams(); ++i) v[(size_t)i] = param(i).def;
            for (const auto& o : overrides) v[(size_t)o.first] = o.second;
            addProgram(name, std::move(v));
        };
#include "presets.inc"
    }

    void prepare(double sampleRate, int /*maxBlockSize*/) override
    {
        sr_ = (float)sampleRate;
        for (auto& v : voices_)
        {
            v.lad.setSampleRate(sampleRate);
            v.e1.setSampleRate(sampleRate); v.e2.setSampleRate(sampleRate);
        }
        controllers_.prepare(sampleRate, 10.0f);
        volume_.setTime(10.0f, sampleRate);
        volume_.snap(dbToGain(get(kVolume)));
        fx_.prepare(sampleRate);
    }

    void reset() override
    {
        for (int i = 0; i < kNumVoices; ++i)
        {
            Voice& v = voices_[i];
            v.e1.reset(); v.e2.reset(); v.lad.reset(); v.svf.reset(); v.note = -1;
            v.l1ph = 0.25f * (float)i; v.l2ph = 0.25f * (float)i;
        }
        for (auto& g : groups_) g = Group();
        stackN_ = 0; sustainDown_ = false; physN_ = 0; arpN_ = 0; stopArp();
        controllers_.reset();
        volume_.snap(dbToGain(get(kVolume)));
        lastMode_ = -1; lastArp_ = false;
        fx_.reset();
    }

    void process(mpc::ProcessContext& ctx) override
    {
        ctx_ = &ctx;
        updateBlockSettings(ctx);

        float* L = ctx.outputs[0];
        float* R = ctx.numOutputs > 1 ? ctx.outputs[1] : ctx.outputs[0];
        std::memset(L, 0, sizeof(float) * (size_t)ctx.numFrames);
        if (R != L) std::memset(R, 0, sizeof(float) * (size_t)ctx.numFrames);

        int pos = 0;
        for (int e = 0; e < ctx.numMidiEvents; ++e)
        {
            const mpc::MidiEvent& ev = ctx.midi[e];
            if (ev.sampleOffset > pos) { renderWithArp(L, R, pos, ev.sampleOffset); pos = ev.sampleOffset; }
            handleMidi(ev);
        }
        renderWithArp(L, R, pos, ctx.numFrames);

        for (int i = 0; i < ctx.numFrames; ++i)
        {
            const float g = volume_.process();
            L[i] = softClip(L[i] * g);
            R[i] = softClip(R[i] * g);
        }
        if (R != L) fx_.process(L, R, ctx.numFrames, ctx.transport.bpm, readFx());
    }

private:
    static constexpr int kNumVoices = 16;   // Poly: 16 groups x 1 voice; Unison: 1 group x 4 voices
    static constexpr int kChunk = 64;
    static constexpr int kCtrlMask = 15;       // control-rate update every 16 samples
    static constexpr int kMaxHeld = 16;

    struct Voice
    {
        Osc o2; float ph1 = 0.0f, ph1b = 0.0f;
        Ladder lad; Svf2 svf;
        ADSR e1, e2;
        Smoother glide;                // MIDI note number (semitones)
        Xorshift32 rng{0x2545F491u};
        int note = -1;
        float velGain = 1.0f, velN = 1.0f, detuneCt = 0.0f, gl = 0.7f, gr = 0.7f, gain = 1.0f, pan = 0.0f;
        float l1ph = 0.0f, l2ph = 0.0f, l1sh = 0.0f, l2sh = 0.0f, dLfo2 = 0.0f;
        float inc1 = 0.0f, inc2 = 0.0f, ctrl1 = 0.5f, noiseLvl = 0.0f, ampMod = 1.0f, cutHz = 1000.0f, nzState = 0.0f;
        int mip = 0, ma = 0, mb = 0; float mf = 0.0f; float f1 = 0.0f; bool w1 = false;
        int ctrl = 0;
    };
    struct Group { int note = -1; int vel = 0; bool gate = false, sustained = false; uint32_t order = 0; };
    struct Held { int note = 0; int vel = 0; bool held = false; };
    struct Key { int note = 0; int vel = 0; };

    struct Settings
    {
        int mode = 0, nv = 1, groups = 16;
        bool single = false, arpOn = false;
        int o1Wave = 0, o2Wave = 0, o2Mod = 0, fType = 0, o1Oct = 0, l1Shape = 2, l2Shape = 2;
        float ctrl = 0.5f, semi2 = 0, l1 = 1, l2 = 0, noise = 0, cutoff = 3000, reso = 0.2f, eg1 = 0.3f, keyTrk = 0.5f, dist = 0, velSens = 0.4f;
        float l1Rate = 5, l2Rate = 3, wheelVib = 0.4f; bool l1Key = false, l2Key = false, l1Tempo = false; int l1Div = 7;
        int pSrc[4] = {0, 0, 0, 0}, pDst[4] = {0, 0, 0, 0}; float pAmt[4] = {0, 0, 0, 0};
        float detune = 12, spread = 0.5f, portaMs = 0, bendRange = 2, drift = 0.3f;
        int arpType = 0, arpRange = 1, arpRes = 4; float arpGate = 0.7f, arpSwing = 0.0f; bool arpLatch = false;
        double bpm = 120.0;
    } s_{};

    // ----- per-block settings -------------------------------------------------
    void updateBlockSettings(mpc::ProcessContext& ctx)
    {
        refreshMode();
        s_.o1Wave = getInt(kO1Wave); s_.o2Wave = getInt(kO2Wave); s_.o2Mod = getInt(kO2Mod); s_.fType = getInt(kFType);
        s_.o1Oct = getInt(kO1Oct); s_.ctrl = get(kO1Ctrl) * 0.01f; s_.semi2 = (float)getInt(kO2Semi) + get(kO2Tune) * 0.01f;
        s_.l1 = get(kO1Level) * 0.01f; s_.l2 = get(kO2Level) * 0.01f; s_.noise = get(kNoise) * 0.01f;
        s_.cutoff = get(kCutoff); s_.reso = get(kReso) * 0.01f; s_.eg1 = get(kEg1Int) * 0.01f; s_.keyTrk = get(kKeyTrack) * 0.01f;
        s_.dist = get(kDistortion) * 0.01f; s_.velSens = get(kVelSens) * 0.01f;
        s_.l1Shape = getInt(kL1Shape); s_.l1Rate = get(kL1Rate); s_.l1Key = getBool(kL1KeySync); s_.l1Tempo = getBool(kL1TempoSync); s_.l1Div = getInt(kL1Div);
        s_.l2Shape = getInt(kL2Shape); s_.l2Rate = get(kL2Rate); s_.l2Key = getBool(kL2KeySync);
        s_.wheelVib = get(kWheelVib) * 0.01f;
        for (int p = 0; p < 4; ++p)
        {
            s_.pSrc[p] = getInt(kP1Src + p * 3); s_.pDst[p] = getInt(kP1Dest + p * 3); s_.pAmt[p] = get(kP1Amt + p * 3) * 0.01f;
        }
        s_.detune = get(kDetune); s_.spread = get(kSpread) * 0.01f; s_.drift = get(kDrift) * 0.01f;
        s_.portaMs = glideKnobToMs(get(kGlide)); s_.bendRange = (float)getInt(kBendRange);
        s_.arpType = getInt(kArpType); s_.arpRange = getInt(kArpRange); s_.arpRes = getInt(kArpRes);
        s_.arpGate = get(kArpGate) * 0.01f; s_.arpSwing = get(kArpSwing) * 0.01f; s_.arpLatch = getBool(kArpLatch);
        s_.bpm = ctx.transport.bpm;
        const bool arp = getBool(kArpOn);
        if (arp != lastArp_) { panic(); physN_ = 0; arpN_ = 0; stopArp(); lastArp_ = arp; }
        s_.arpOn = arp;

        volume_.setTarget(dbToGain(get(kVolume)));
        const float a1 = get(kE1A), d1 = get(kE1D), s1 = get(kE1S) * 0.01f, r1 = get(kE1R);
        const float a2 = get(kE2A), d2 = get(kE2D), s2 = get(kE2S) * 0.01f, r2 = get(kE2R);
        for (auto& v : voices_)
        {
            v.e1.set(a1, d1, s1, r1); v.e2.set(a2, d2, s2, r2);
            v.glide.setTime(s_.portaMs, ctx.sampleRate);
        }
    }

    void refreshMode()
    {
        const int mode = getInt(kMode);
        if (mode != lastMode_) { panic(); lastMode_ = mode; }
        s_.mode = mode;
        s_.nv = (mode == 2) ? 4 : 1;
        s_.groups = (mode == 0) ? kNumVoices : 1;
        s_.single = getInt(kTrigger) == 1;
    }

    big::FxParams readFx() const
    {
        big::FxParams p;
        p.eqOn = getBool(kEqOn); p.eqLowF = get(kEqLowFreq); p.eqLowG = get(kEqLowGain); p.eqMidF = get(kEqMidFreq);
        p.eqMidQ = get(kEqMidQ); p.eqMidG = get(kEqMidGain); p.eqHighF = get(kEqHighFreq); p.eqHighG = get(kEqHighGain); p.eqOut = get(kEqOutput);
        static const int stg[5] = {2, 4, 6, 8, 12};
        p.phOn = getBool(kPhOn); p.phRate = get(kPhRate); p.phDepth = get(kPhDepth) * 0.01f; p.phCenter = get(kPhCenter);
        p.phFb = get(kPhFeedback) * 0.01f; p.phStages = stg[clamp(getInt(kPhStages), 0, 4)]; p.phMix = get(kPhMix) * 0.01f;
        p.chOn = getBool(kChOn); p.chSpeed = get(kChSpeed); p.chDepth = get(kChDepth) * 0.01f; p.chSpread = get(kChSpread) * 0.01f;
        p.chInt = get(kChIntensity) * 0.01f; p.chMix = get(kChMix) * 0.01f;
        p.dlOn = getBool(kDlOn); p.dlSync = getBool(kDlSync); p.dlTimeMs = get(kDlTime); p.dlDiv = getInt(kDlDiv);
        p.dlRatio = get(kDlRatio) * 0.01f; p.dlHpf = get(kDlHpf); p.dlWidth = get(kDlWidth) * 0.01f; p.dlFb = get(kDlFeedback) * 0.01f;
        p.dlDamp = get(kDlDamp); p.dlReso = get(kDlReso) * 0.01f; p.dlResoF = get(kDlResoFreq); p.dlMix = get(kDlMix) * 0.01f;
        p.flOn = getBool(kFlOn); p.flRate = get(kFlRate); p.flDepth = get(kFlDepth) * 0.01f; p.flDelayMs = get(kFlDelay);
        p.flFb = get(kFlFeedback) * 0.01f; p.flSpread = get(kFlSpread) * 0.01f; p.flMix = get(kFlMix) * 0.01f;
        p.rvOn = getBool(kRvOn); p.rvType = getInt(kRvType); p.rvSize = get(kRvSize) * 0.01f; p.rvDecay = get(kRvDecay);
        p.rvPreMs = get(kRvPreDelay); p.rvDamp = get(kRvDamp); p.rvShim = get(kRvShimmer) * 0.01f; p.rvShimPitch = getInt(kRvShimPitch);
        p.rvMix = get(kRvMix) * 0.01f;
        const int mf = getInt(kMfType);
        if (mf != 0)
        {
            p.chOn = p.phOn = p.flOn = false;
            const float rate = get(kMfRate), dep = get(kMfDepth) * 0.01f, fb = get(kMfFeedback) * 0.01f, mix = get(kMfMix) * 0.01f;
            const float spr = get(kMfSpread) * 0.01f, tone = get(kMfTone) * 0.01f;
            if (mf == 1) { p.chOn = true; p.chSpeed = rate; p.chDepth = dep; p.chSpread = spr; p.chInt = std::fabs(fb); p.chMix = mix; }
            else if (mf == 2) { p.phOn = true; p.phRate = rate; p.phDepth = dep; p.phFb = fb; p.phCenter = 100.0f * std::pow(50.0f, tone); p.phStages = stg[clamp(getInt(kMfStages), 0, 4)]; p.phMix = mix; }
            else { p.flOn = true; p.flRate = rate; p.flDepth = dep; p.flFb = fb; p.flSpread = spr; p.flDelayMs = 0.2f * std::pow(50.0f, tone); p.flMix = mix; }
        }
        return p;
    }

    // ----- MIDI -------------------------------------------------------------
    void synthOn(int note, int vel) { if (s_.groups > 1) polyNoteOn(note, vel); else monoNoteOn(note, vel); }
    void synthOff(int note) { if (s_.groups > 1) polyNoteOff(note); else monoNoteOff(note); }

    void handleMidi(const mpc::MidiEvent& ev)
    {
        if (ev.isNoteOn()) { if (s_.arpOn) arpNoteOn(ev.note(), ev.velocity()); else synthOn(ev.note(), ev.velocity()); }
        else if (ev.isNoteOff()) { if (s_.arpOn) arpNoteOff(ev.note()); else synthOff(ev.note()); }
        else if (ev.isProgramChange()) selectBankProgram(ev.data[1]);
        else if (ev.isAllNotesOff()) { panic(); physN_ = 0; arpN_ = 0; stopArp(); }
        else if (ev.isController() && ev.controller() == 0) bankSel_ = ev.controllerValue();   // bank select MSB: 0..kNumBanks-1
        else if (ev.isController() && ev.controller() == kPresetCC) selectBankProgram(ev.controllerValue());
        else if (ev.isController() && ev.controller() == cc::Sustain)
        {
            controllers_.handle(ev);
            const bool down = ev.controllerValue() >= 64;
            sustainDown_ = down;
            if (!down) pedalUp();
        }
        else if (ev.isPitchBend()) { bendNorm_ = (float)ev.pitchBend() / 8192.0f; bendSemis_ = bendNorm_ * s_.bendRange; }
        else controllers_.handle(ev);
    }

    // Program Change / CC3 pick a program inside the bank chosen with CC0 (bank 0 = the first bank).
    void selectBankProgram(int p)
    {
        const int b = bankSel_ < kNumBanks ? bankSel_ : 0;
        if (p >= 0 && p < kBankSize[b]) selectProgram(kBankStart[b] + p);
    }

    void selectProgram(int index)
    {
        if (index < 0 || index >= (int)programs_.size()) return;
        currentProgram_ = index;
        const mpc::Program& p = programs_[(size_t)index];
        for (int k = 0; k < numParams() && k < (int)p.plainValues.size(); ++k) set(k, p.plainValues[(size_t)k]);
        refreshMode();
        if (ctx_) updateBlockSettings(*ctx_);
    }

    void panic()
    {
        for (auto& v : voices_) { v.e1.noteOff(); v.e2.noteOff(); }
        for (auto& g : groups_) { g.gate = false; g.sustained = false; }
        stackN_ = 0; sustainDown_ = false;
    }

    void releaseGroup(int g)
    {
        for (int k = 0; k < s_.nv; ++k) { Voice& v = voices_[g * s_.nv + k]; v.e1.noteOff(); v.e2.noteOff(); }
        groups_[g].gate = false; groups_[g].sustained = false;
    }

    bool groupSounding(int g) const
    {
        for (int k = 0; k < s_.nv; ++k) if (voices_[g * s_.nv + k].e2.isActive()) return true;
        return false;
    }

    static float driftFor(int voiceIndex)
    {
        static const float d[8] = {-2.1f, 1.7f, -0.9f, 2.6f, -1.4f, 0.8f, 2.2f, -2.7f};
        return d[voiceIndex & 7];
    }

    void startGroup(int g, int note, int vel, bool glideFromRinging)
    {
        Group& gr = groups_[g];
        gr.note = note; gr.vel = vel; gr.gate = true; gr.sustained = false; gr.order = ++counter_;
        const int nv = s_.nv;
        const float velGain = lerp(1.0f, (float)vel / 127.0f, s_.velSens);
        for (int k = 0; k < nv; ++k)
        {
            Voice& v = voices_[g * nv + k];
            const bool ringing = v.e2.isActive();
            float pan;
            if (s_.mode != 2) { v.detuneCt = driftFor(g * nv + k) * s_.drift; pan = clamp((note - 60) / 36.0f, -1.0f, 1.0f) * s_.spread * 0.6f; }
            else { const float u = (float)k / (float)(nv - 1) * 2.0f - 1.0f; v.detuneCt = u * s_.detune + driftFor(k) * s_.drift; pan = u * s_.spread * 0.9f; }
            v.pan = pan;
            v.gain = 1.0f / std::sqrt((float)nv);
            v.velGain = velGain; v.velN = (float)vel / 127.0f;
            if (glideFromRinging && ringing && s_.portaMs > 0.0f) v.glide.setTarget((float)note); else v.glide.snap((float)note);
            if (!ringing) { v.ph1 = 0.0f; v.ph1b = 0.37f; v.o2.ph = (s_.mode == 2) ? std::fmod(0.137f * (float)(k + 1), 1.0f) : 0.0f; v.lad.reset(); v.svf.reset(); }
            if (s_.l1Key) v.l1ph = 0.0f;
            if (s_.l2Key) v.l2ph = 0.0f;
            v.note = note;
            v.e1.noteOn(); v.e2.noteOn();
            v.ctrl = 0;
        }
    }

    void polyNoteOn(int note, int vel)
    {
        int g = -1;
        for (int i = 0; i < s_.groups; ++i) if (groups_[i].note == note && (groups_[i].gate || groupSounding(i))) { g = i; break; }
        if (g < 0) for (int i = 0; i < s_.groups; ++i) if (!groups_[i].gate && !groupSounding(i)) { g = i; break; }
        if (g < 0) { uint32_t best = 0xFFFFFFFFu; for (int i = 0; i < s_.groups; ++i) if (!groups_[i].gate && groups_[i].order < best) { best = groups_[i].order; g = i; } }
        if (g < 0) { uint32_t best = 0xFFFFFFFFu; for (int i = 0; i < s_.groups; ++i) if (groups_[i].order < best) { best = groups_[i].order; g = i; } }
        if (g < 0) g = 0;
        startGroup(g, note, vel, false);
    }

    void polyNoteOff(int note)
    {
        for (int i = 0; i < s_.groups; ++i)
            if (groups_[i].gate && groups_[i].note == note)
            {
                if (sustainDown_) { groups_[i].sustained = true; groups_[i].gate = false; }
                else releaseGroup(i);
            }
    }

    // mono / unison: one group, note stack, last-note priority
    void monoNoteOn(int note, int vel)
    {
        removeHeld(note);
        if (stackN_ == kMaxHeld) { for (int i = 1; i < kMaxHeld; ++i) stack_[i - 1] = stack_[i]; --stackN_; }
        stack_[stackN_++] = Held{note, vel, true};
        monoRetarget(true);
    }
    void monoNoteOff(int note)
    {
        for (int i = 0; i < stackN_; ++i)
            if (stack_[i].note == note && stack_[i].held)
            {
                if (sustainDown_) stack_[i].held = false; else removeAt(i);
                break;
            }
        monoRetarget(false);
    }
    void removeAt(int i) { for (int k = i + 1; k < stackN_; ++k) stack_[k - 1] = stack_[k]; --stackN_; }
    void removeHeld(int note) { for (int i = 0; i < stackN_; ++i) if (stack_[i].note == note) { removeAt(i); return; } }

    void pedalUp()
    {
        if (s_.groups > 1) { for (int i = 0; i < s_.groups; ++i) if (groups_[i].sustained) releaseGroup(i); }
        else { for (int i = stackN_ - 1; i >= 0; --i) if (!stack_[i].held) removeAt(i); monoRetarget(false); }
    }

    void monoRetarget(bool newPress)
    {
        Group& g = groups_[0];
        if (stackN_ == 0) { if (g.gate) releaseGroup(0); return; }
        const Held& t = stack_[stackN_ - 1];
        if (!g.gate) { startGroup(0, t.note, t.vel, true); return; }
        const bool changed = (t.note != g.note);
        if (changed)
        {
            g.note = t.note;
            for (int k = 0; k < s_.nv; ++k)
            {
                Voice& v = voices_[k];
                if (s_.portaMs > 0.0f) v.glide.setTarget((float)t.note); else v.glide.snap((float)t.note);
                v.note = t.note;
            }
        }
        if (!s_.single && (newPress || changed))
            for (int k = 0; k < s_.nv; ++k) { Voice& v = voices_[k]; v.e1.noteOn(); v.e2.noteOn(); v.ctrl = 0; }
    }

    // ----- arpeggiator ---------------------------------------------------------
    void arpNoteOn(int note, int vel)
    {
        if (s_.arpLatch && physN_ == 0) { arpN_ = 0; stopArp(); }
        bool have = false;
        for (int i = 0; i < physN_; ++i) if (phys_[i].note == note) have = true;
        if (!have && physN_ < kMaxHeld) phys_[physN_++] = Key{note, vel};
        for (int i = 0; i < arpN_; ++i) if (arpNotes_[i].note == note) { arpNotes_[i].vel = vel; return; }
        if (arpN_ >= kMaxHeld) return;
        int j = arpN_++;
        while (j > 0 && arpNotes_[j - 1].note > note) { arpNotes_[j] = arpNotes_[j - 1]; --j; }
        arpNotes_[j] = Key{note, vel};
        if (arpN_ == 1 || !arpRunning_) { arpRunning_ = true; arpPos_ = 0; arpStep_ = 0; nextStep_ = 0.0; }
    }
    void arpNoteOff(int note)
    {
        for (int i = 0; i < physN_; ++i) if (phys_[i].note == note) { for (int k = i + 1; k < physN_; ++k) phys_[k - 1] = phys_[k]; --physN_; break; }
        if (s_.arpLatch) return;
        for (int i = 0; i < arpN_; ++i) if (arpNotes_[i].note == note) { for (int k = i + 1; k < arpN_; ++k) arpNotes_[k - 1] = arpNotes_[k]; --arpN_; break; }
        if (arpN_ == 0) stopArp();
    }
    void arpReleaseCurrent()
    {
        for (int i = 0; i < curN_; ++i) synthOff(cur_[i]);
        curN_ = 0; gateOpen_ = false;
    }
    void stopArp() { arpReleaseCurrent(); arpRunning_ = false; arpPos_ = 0; arpStep_ = 0; nextStep_ = 0.0; gateOff_ = 0.0; }

    void arpFire()
    {
        if (!arpRunning_) return;
        if (gateOpen_ && gateOff_ <= 0.0) arpReleaseCurrent();
        if (nextStep_ > 0.0) return;
        if (arpN_ == 0) { stopArp(); return; }
        arpReleaseCurrent();
        const int n = arpN_, total = n * s_.arpRange;
        const float stepBase = beatsToSamples(divisionBeats(s_.arpRes), s_.bpm, sr_);
        if (s_.arpType == 5)
        {
            for (int i = 0; i < n && curN_ < kMaxHeld; ++i) { synthOn(arpNotes_[i].note, arpNotes_[i].vel); cur_[curN_++] = arpNotes_[i].note; }
        }
        else
        {
            int idx = 0;
            switch (s_.arpType)
            {
                case 0: idx = arpPos_ % total; break;
                case 1: idx = total - 1 - (arpPos_ % total); break;
                case 2: { const int per = std::max(1, 2 * total - 2); const int p = arpPos_ % per; idx = p < total ? p : per - p; break; }
                case 3: { const int per = 2 * total; const int p = arpPos_ % per; idx = p < total ? p : per - 1 - p; break; }
                default: idx = (int)(arpRng_.next() % (uint32_t)total); break;
            }
            ++arpPos_;
            const int note = clamp(arpNotes_[idx % n].note + 12 * (idx / n), 0, 127);
            synthOn(note, arpNotes_[idx % n].vel); cur_[curN_++] = note;
        }
        const float sw = s_.arpSwing;
        const float len = stepBase * ((arpStep_ & 1) == 0 ? 1.0f + sw : 1.0f - sw);
        ++arpStep_;
        nextStep_ += len;
        gateOff_ = len * s_.arpGate; gateOpen_ = true;
    }

    void renderWithArp(float* L, float* R, int from, int to)
    {
        while (from < to)
        {
            int n = to - from;
            if (s_.arpOn && arpRunning_)
            {
                arpFire();
                double lim = nextStep_;
                if (gateOpen_ && gateOff_ < lim) lim = gateOff_;
                int m = (int)std::ceil(lim); if (m < 1) m = 1;
                if (m < n) n = m;
            }
            render(L, R, from, from + n);
            from += n;
            if (s_.arpOn && arpRunning_) { nextStep_ -= n; if (gateOpen_) gateOff_ -= n; }
        }
    }

    // ----- render -----------------------------------------------------------
    void render(float* L, float* R, int from, int to)
    {
        while (from < to)
        {
            const int n = (to - from) < kChunk ? (to - from) : kChunk;
            for (int i = 0; i < n; ++i) controllers_.tick();
            wheel_ = controllers_.modWheel();
            for (int vi = 0; vi < kNumVoices; ++vi)
            {
                Voice& v = voices_[vi];
                if (!v.e2.isActive()) continue;
                renderVoice(v, L + from, (L == R) ? nullptr : R + from, n);
            }
            from += n;
        }
    }

    static float lfoShape(int shape, float ph, float sh, bool second)
    {
        switch (shape)
        {
            case 0: return 2.0f * ph - 1.0f;
            case 1: return ph < 0.5f ? 1.0f : -1.0f;
            case 2: return second ? std::sin(6.2831853f * ph) : 4.0f * std::fabs(ph - 0.5f) - 1.0f;
            default: return sh;
        }
    }

    void controlUpdate(Voice& v, float fe, float ae)
    {
        const float step = 16.0f / sr_;
        const float r1 = s_.l1Tempo ? 1.0f / std::max(0.001f, beatsToSeconds(divisionBeats(s_.l1Div), s_.bpm)) : s_.l1Rate;
        v.l1ph += r1 * step; if (v.l1ph >= 1.0f) { v.l1ph -= std::floor(v.l1ph); v.l1sh = v.rng.nextBipolar(); }
        const float r2 = s_.l2Rate * std::exp2(clamp(v.dLfo2 * 3.0f, -6.0f, 6.0f));
        v.l2ph += r2 * step; if (v.l2ph >= 1.0f) { v.l2ph -= std::floor(v.l2ph); v.l2sh = v.rng.nextBipolar(); }
        const float lfo1 = lfoShape(s_.l1Shape, v.l1ph, v.l1sh, false);
        const float lfo2 = lfoShape(s_.l2Shape, v.l2ph, v.l2sh, true);

        const float baseNote = v.glide.value() + v.detuneCt * 0.01f;
        float src[8] = {fe, ae, lfo1, lfo2, v.velN, bendNorm_, wheel_, clamp((baseNote - 60.0f) / 36.0f, -1.0f, 1.0f)};
        float d[8] = {0, 0, 0, 0, 0, 0, 0, 0};
        for (int p = 0; p < 4; ++p) if (s_.pAmt[p] != 0.0f) d[s_.pDst[p]] += src[s_.pSrc[p]] * s_.pAmt[p];
        v.dLfo2 = d[7];

        const float note = baseNote + bendSemis_ + d[0] * 12.0f + lfo1 * wheel_ * s_.wheelVib * 1.0f;
        v.inc1 = midiToHz(note + 12.0f * (float)s_.o1Oct) / sr_;
        v.inc2 = midiToHz(note + s_.semi2 + d[1] * 12.0f) / sr_;
        v.ctrl1 = clamp(s_.ctrl + d[2] * 0.5f, 0.0f, 1.0f);
        v.noiseLvl = clamp(s_.noise + d[3], 0.0f, 1.0f);
        v.ampMod = clamp(1.0f + d[5], 0.0f, 2.0f);
        float pan = clamp(v.pan + d[6], -1.0f, 1.0f); equalPowerPan(pan, v.gl, v.gr);
        const float oct = s_.eg1 * fe * 6.0f + s_.keyTrk * (baseNote - 60.0f) / 12.0f + d[4] * 4.0f;
        v.cutHz = s_.cutoff * std::exp2(clamp(oct, -10.0f, 10.0f));
        if (s_.fType == 0) v.lad.set(v.cutHz, s_.reso); else v.svf.set(v.cutHz, s_.reso, sr_);

        // table selection
        const float ih = 0.5f / std::max(v.inc1, 1.0e-5f);
        v.mip = ih >= 64.0f ? 0 : ih >= 20.0f ? 1 : ih >= 6.0f ? 2 : 3;
        const float m = v.ctrl1 * (float)(kShapes - 1);
        v.ma = std::min((int)m, kShapes - 2); v.mb = v.ma + 1; v.mf = m - (float)v.ma;
    }

    inline float tableRead(const Voice& v, int fam) const
    {
        const float pos = v.ph1 * (float)kTabN;
        const int i = (int)pos; const float fr = pos - (float)i;
        const float* a = g_tab[fam][v.ma][v.mip]; const float* b = g_tab[fam][v.mb][v.mip];
        const float ya = a[i] + (a[i + 1] - a[i]) * fr, yb = b[i] + (b[i + 1] - b[i]) * fr;
        return ya + (yb - ya) * v.mf;
    }

    inline float osc1Sample(Voice& v)
    {
        const float dt = clamp(v.inc1, 1.0e-5f, 0.45f);
        float y = 0.0f;
        switch (s_.o1Wave)
        {
            case 0:
            {
                y = 2.0f * v.ph1 - 1.0f - Osc::blep(v.ph1, dt);
                if (v.ctrl1 > 0.02f)
                {
                    const float dtb = clamp(dt * (1.0f + v.ctrl1 * 0.03f), 1.0e-5f, 0.45f);
                    const float yb = 2.0f * v.ph1b - 1.0f - Osc::blep(v.ph1b, dtb);
                    v.ph1b += dtb; if (v.ph1b >= 1.0f) v.ph1b -= 1.0f;
                    y = 0.5f * (y + yb) * 1.1f;
                }
                break;
            }
            case 1:
            {
                const float pw = 0.05f + 0.9f * v.ctrl1;
                float t2 = v.ph1 - pw; if (t2 < 0.0f) t2 += 1.0f;
                y = (v.ph1 < pw ? 1.0f : -1.0f) + Osc::blep(v.ph1, dt) - Osc::blep(t2, dt);
                y -= (2.0f * pw - 1.0f);
                break;
            }
            case 2: case 3:
            {
                y = (s_.o1Wave == 2) ? 4.0f * std::fabs(v.ph1 - 0.5f) - 1.0f : std::sin(6.2831853f * v.ph1);
                if (v.ctrl1 > 0.02f) { const float k = 1.0f + v.ctrl1 * 6.0f; y = fastTanh(y * k) / fastTanh(k); }
                break;
            }
            case 4: case 5: case 6: case 7: case 8:
                y = tableRead(v, s_.o1Wave - 4); break;
            default:
            {
                const float w = v.rng.nextBipolar();
                const float a = 1.0f - 0.9f * v.ctrl1;           // Ctrl darkens the noise
                v.nzState += a * (w - v.nzState); y = v.nzState * (1.0f + 1.5f * (1.0f - a));
                break;
            }
        }
        v.ph1 += dt; v.w1 = false;
        if (v.ph1 >= 1.0f) { v.ph1 -= 1.0f; v.w1 = true; v.f1 = v.ph1 / dt; }
        return y;
    }

    void renderVoice(Voice& v, float* L, float* R, int n)
    {
        const bool needO2 = s_.l2 > 0.0f || s_.o2Mod != 0;
        const bool syncOn = (s_.o2Mod & 2) != 0, ringOn = (s_.o2Mod & 1) != 0;
        for (int i = 0; i < n; ++i)
        {
            const float fe = v.e1.process(), ae = v.e2.process();
            if ((v.ctrl++ & kCtrlMask) == 0) controlUpdate(v, fe, ae);
            v.glide.process();

            const float y1 = osc1Sample(v);                       // OSC1 is the sync master
            float y2 = 0.0f; bool w2 = false; float f2 = 0.0f;
            if (syncOn && v.w1) v.o2.ph = std::fmod(v.f1 * v.inc2, 1.0f);
            if (needO2) y2 = v.o2.tick(v.inc2, s_.o2Wave, w2, f2);
            const float o2s = ringOn ? y1 * y2 : y2;
            float x = (y1 * s_.l1 + o2s * s_.l2 + (v.noiseLvl > 0.0f ? v.rng.nextBipolar() * v.noiseLvl : 0.0f)) * 0.5f;

            if (s_.fType == 0) x = v.lad.process(x);
            else x = v.svf.process(x, s_.fType - 1);
            if (s_.dist > 0.0f) { const float g = 1.0f + s_.dist * 9.0f; x = fastTanh(x * g * 1.5f) * (0.8f / std::sqrt(g)); }

            const float o = x * ae * v.velGain * v.gain * v.ampMod * 1.6f;
            L[i] += o * v.gl;
            if (R) R[i] += o * v.gr;
        }
    }

    // ----- state ------------------------------------------------------------
    Voice voices_[kNumVoices];
    Group groups_[kNumVoices];
    Held stack_[kMaxHeld];
    int stackN_ = 0;
    int bankSel_ = 0;
    bool sustainDown_ = false;
    int lastMode_ = -1; bool lastArp_ = false;
    uint32_t counter_ = 0;
    float bendSemis_ = 0.0f, bendNorm_ = 0.0f, wheel_ = 0.0f;
    float sr_ = 44100.0f;
    MidiControllers controllers_;
    Smoother volume_;
    big::FxChain fx_;
    mpc::ProcessContext* ctx_ = nullptr;
    // arpeggiator
    Key phys_[kMaxHeld], arpNotes_[kMaxHeld];
    int physN_ = 0, arpN_ = 0, arpPos_ = 0, arpStep_ = 0, curN_ = 0, cur_[kMaxHeld] = {0};
    bool arpRunning_ = false, gateOpen_ = false;
    double nextStep_ = 0.0, gateOff_ = 0.0;
    Xorshift32 arpRng_{0x1234567u};
};

MPC_PLUGIN_ENTRY(MicroKLONE)
