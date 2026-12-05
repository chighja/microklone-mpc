set -e
cd /home/claude/microklone-mpc/presets
for k in 1 2; do python3 trim2.py; python3 presets_micro/gen_presets.py spec_mk; (cd /home/claude/mpc-plugin-builder-sdk && python3 tools/build.py plugins/MicroKLONE --target native --no-ui >/dev/null 2>&1); done
SPEC=spec_mk python3 sweep_micro.py > /tmp/sweep_out2.txt 2>&1
echo done > /tmp/loop_done
