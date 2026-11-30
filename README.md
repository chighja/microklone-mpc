<p align="center"><img src="branding/big1990-logo.png" alt="BIG1990" width="220"></p>

# MicroKLONE

## Screens (approximate previews)
Mock-ups rendered from the real skin graphics with sample values; the plugin runs on the MPC touchscreen (1280x628).

**OSC**

![MicroKLONE OSC](docs/previews/microklone-osc.jpg)

**FILTER**

![MicroKLONE FILTER](docs/previews/microklone-filter.jpg)

**ARP LFO**

![MicroKLONE ARP LFO](docs/previews/microklone-arp-lfo.jpg)

**PATCH**

![MicroKLONE PATCH](docs/previews/microklone-patch.jpg)

**EQ MODFX**

![MicroKLONE EQ MODFX](docs/previews/microklone-eq-modfx.jpg)

**DELAY VERB**

![MicroKLONE DELAY VERB](docs/previews/microklone-delay-verb.jpg)


A compact 16-voice synth for the MPC, inspired by the classic small-keyboard "analog-modelling + digital waves" style. Original design: it is not an emulation or sample copy of any hardware, and its patches are original.

## Sound engine
- **Voices:** 16. Modes: **Poly**, **Mono** (last-note priority, glide, Trigger Multi/Single) and **Unison** (4 stacked voices, last-note priority).
- **Osc 1:** Saw, Square, Triangle, Sine, Vox (4 vowels), Organ, E.Piano, Bell, Digital, Noise. **Ctrl** knob: detune-saw, pulse width, wave-fold, or a morph through 4 wave shapes. Octave -2..+2.
- **Osc 2:** Saw / Square / Triangle, semitone and fine tune, Mod = Off / Ring / Sync / Ring+Sync (Osc 1 is the sync master, so sweep Osc 2 pitch).
- **Mixer:** Osc 1, Osc 2, Noise. **Filter:** LP24, LP12, BP12, HP12 with cutoff, resonance, EG1 intensity and key track. Distortion, velocity sensitivity.
- **EG1** (filter) and **EG2** (amp): ADSR. **LFO 1** (Saw / Square / Triangle / S&H, key sync, tempo sync) and **LFO 2** (Saw / Square / Sine / S&H, key sync).
- **Virtual patch (4):** Source (EG1, EG2, LFO1, LFO2, Velocity, Pitch Bend, Mod Wheel, Key Track) -> Destination (Pitch, Osc2 Pitch, Osc1 Ctrl, Noise, Cutoff, Amp, Pan, LFO2 Freq), bipolar amount.
- **Arpeggiator:** Up / Down / Alt1 / Alt2 / Random / Trigger, 1-4 octave range, resolution, gate, swing, latch. Syncs to the host tempo.
- **Effects:** EQ, one Mod FX at a time (Chorus / Phaser / Flanger), Delay and Reverb (Room / Hall / Plate / Shimmer). Each preset stores its own settings.
- **Glide** is a 0-10 knob (4 is about 0.2 s).

## Pages
OSC, FILTER, MOD (LFOs + arpeggiator), PATCH (virtual patches), EQ CHORUS, PHASE DELAY. A few advanced delay and phaser settings (Delay HPF/Ratio/Reso, Phaser Center) are set by presets but not shown on screen.

## Presets (128, 8 banks of 16)
Select with MIDI Program Change (0-127), or CC 3 (value 0-127) as a fallback. Preset names are descriptive of the sound types. Mono patches use last-note priority and no preset's Glide is above 4.
- **Trance** (0-15): Supersaw Lead, Trance Gate Pad, Rave Stab, Sync Trance Lead, Acid Trance Arp, Pluck Arp 16, Trance Pad, Epic Chords, Uplifter Riser, Gated Saw Chord, Fifths Lead, Trance Bass, Bell Arp, Digi Arp, Sweep Lead, Dream Pad
- **Techno** (16-31): Warehouse Stab, Dub Chord, Acid Line, Detroit Strings, Pulse Bass, Rubber Bass, Hoover Lead, Ring Perc, Industrial Hit, Techno Arp Up, Dark Pad, Filter Bleep, Square Stab, Noise Sweep, Machine Pluck, Mono Sequence
- **Electro** (32-47): Electro Lead, Pop Synth, Robot Vox, Funk Bass, Clap Hit, Space Arp, Glass Pad, Zap Fall, Electro Clav, Bleep Arp, Retro Wave Lead, Dance Stab, Digital Pluck, Wow Bass, Tri Lead, Shimmer
- **Breaks** (48-63): Reese Bass, Neuro Bass, Sub Bass, Hoover Hit, Jungle Stab, Atmo Pad, Slap Bass, Rolling Arp, Sci-Fi Lead, Wobble Bass, Dark Stab, Bell Break, Break Zap, Rain Pad, Pitch Drop, Dub Siren
- **HipHop** (64-79): Smooth E.Piano, Lowrider Bass, Rhodes Chords, Clav Funk, Dirty Organ, Soul Strings, Sine Sub, Talk Lead, Pluck Keys, Vinyl Pad, Brass Hit, Warm Lead, Bell Pluck, Mellow Pad, Sine Whistle, Wah Clav
- **Vintage** (80-95): Analog Brass, Poly Strings, Pulse Pad, Fat Poly, Moog Bass, Classic Sync Lead, PWM Strings, Choir, Full Organ, Vintage E.Piano, Clav, Harpsichord, Flute, Sweep Pad, Brass Stab, Mellow Solo
- **LeadArp** (96-111): Mini Lead, Square Lead, Screamer, Whistle Lead, Unison Fat Lead, Octave Lead, Chip Pulse, Arp Up Saw, Arp Down Pluck, Arp Random Digi, Alt Arp Bell, Trig Chord Arp, Swing Arp, Long Range Arp, Latch Arp Pad, Glide Solo
- **VoxPad** (112-127): Ah Choir, Oh Choir, Oo Choir, Ee Choir, Moving Vowel, Vox Lead, Digi Choir, Space Voices, Breathy Pad, Organ Voices, Ghost Choir, Bell Voices, Vowel Arp, Vox Hit, Warm Aahs, Cosmic Choir

## Not yet checked on MPC hardware
CPU load on the 32-bit MPC models (16 voices with wave tables and filters), the on-screen preset name after a MIDI Program Change, and the real touchscreen layout.


## 1.1.0

- Polyphony raised from 4 to 16 voices (Unison still stacks 4 voices).
- New **Flanger** (Rate, Depth, Delay, Feedback, Spread, Mix).
- New **Reverb** with Room / Hall / Plate / **Shimmer** types (Size, Decay, Pre-Delay, Damp, Shimmer Amount, Shimmer Pitch, Mix).
- Effects order: EQ > Phaser > Flanger > Chorus > Delay > Reverb.
- FX pages are now EQ MODFX and DELAY VERB.
- About 35 presets gained flanger or reverb/shimmer.
- CPU: 16 voices is about 4% of one x86 core in testing; the 32-bit MPC models are not measured.

## 1.2.0

- **Mod FX slot:** one of Chorus / Phaser / Flanger runs at a time (Mod FX Type: Off, Chorus, Phaser, Flanger) with shared Rate, Depth, Feedback, Mix, Spread, Tone and Stages controls. Tone sets the phaser centre or flanger delay; Stages applies to the phaser only; Spread to chorus and flanger. With Type Off the older separate Chorus/Phaser/Flanger switches still work (not shown on screen).
- New ARP LFO page: Arp On and Latch as square lit pad buttons, Type, Range, Resolution, Gate, Swing, plus the LFOs and Wheel Vibrato.
- All On/Off switches are square pad buttons.
- Presets with more than one mod effect now use the single most prominent one.
- Still off-screen: EQ Mid Q, Delay HPF/Ratio/Reso/ResoFreq, Reverb Pre-Delay.

## Repository layout
- `src/`, `plugin.json`, `ui.json`, `assets/`, `skins/`: the plugin project (build with the MPC Plugin SDK `tools/build.py`).
- `presets/presets_micro/`: preset spec and generator (`python3 gen_presets.py spec` writes `src/presets.inc`); `presets/tests/`: loudness and sweep tests.
- `tools/`: skin generators and fonts. `releases/`: packaged zip.

## 1.3.0 - new front panel

Redesigned screens: charcoal panel with orange section bars, LED-ring knobs, backlit pads and LCD value windows. Same sound and parameters as the previous version.
