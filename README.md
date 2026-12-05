# MicroKLONE (BIG1990)

A compact 16-voice synth for the MPC, inspired by the classic small-keyboard "analog-modelling + digital waves" style. Original design: it is not an emulation or sample copy of any hardware.

## Sound engine
- **Voices:** 4. Modes: **Poly**, **Mono** (last-note priority, glide, Trigger Multi/Single) and **Unison** (4 stacked voices, last-note priority).
- **Osc 1:** Saw, Square, Triangle, Sine, Vox (4 vowels), Organ, E.Piano, Bell, Digital, Noise. **Ctrl** knob: detune-saw, pulse width, wave-fold, or a morph through 4 wave shapes. Octave -2..+2.
- **Osc 2:** Saw / Square / Triangle, semitone and fine tune, Mod = Off / Ring / Sync / Ring+Sync (Osc 1 is the sync master, so sweep Osc 2 pitch).
- **Mixer:** Osc 1, Osc 2, Noise. **Filter:** LP24, LP12, BP12, HP12 with cutoff, resonance, EG1 intensity and key track. Distortion, velocity sensitivity.
- **EG1** (filter) and **EG2** (amp): ADSR. **LFO 1** (Saw / Square / Triangle / S&H, key sync, tempo sync) and **LFO 2** (Saw / Square / Sine / S&H, key sync).
- **Virtual patch (4):** Source (EG1, EG2, LFO1, LFO2, Velocity, Pitch Bend, Mod Wheel, Key Track) -> Destination (Pitch, Osc2 Pitch, Osc1 Ctrl, Noise, Cutoff, Amp, Pan, LFO2 Freq), bipolar amount.
- **Arpeggiator:** Up / Down / Alt1 / Alt2 / Random / Trigger, 1-4 octave range, resolution, gate, swing, latch. Syncs to the host tempo.
- **Effects:** EQ, Phaser, Chorus, Delay (each preset stores its own settings).
- **Glide** is a 0-10 knob (4 is about 0.2 s).

## Pages
OSC, FILTER, MOD (LFOs + arpeggiator), PATCH (virtual patches), EQ CHORUS, PHASE DELAY. A few advanced delay and phaser settings (Delay HPF/Ratio/Reso, Phaser Center) are set by presets but not shown on screen.

## Presets (178, 2 banks)
Select with MIDI: CC 0 picks the bank (0 = Classic, 1 = LoFiWave), then Program Change (or CC 3) picks the program inside that bank. On the MPC, use the plugin's program list.

- **Classic** (bank 0, 128 programs): the original built-in set, in eight groups of 16: Trance, Techno, Electro, Breaks, HipHop, Vintage, LeadArp, VoxPad.
- **LoFiWave** (bank 1, 50 programs): 25 lo-fi sounds (dusty keys, tape pads, muted plucks, soft leads, bells) and 25 synthwave sounds (supersaw leads, gated arps, outrun bass, brass, night-drive pads).

Mono programs use last-note priority and no program has Glide above 4. Levels are matched across all programs.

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

## 1.4.0

- All built-in presets replaced with converted microKORG patch sets in six banks (see Presets). Bank select by CC 0.

## 1.5.0

- The original 128 presets are back as the **Classic** bank. The converted microKORG banks were removed.
- New **LoFiWave** bank of 50 lo-fi and synthwave presets. Bank select by CC 0 (0 = Classic, 1 = LoFiWave).
