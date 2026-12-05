import spec, spec_lofi
CLASSIC=[(f"{b} {n}",d) for b,items in spec.BANKS for n,d in items]
BANKS=[("Classic",CLASSIC),("LoFiWave",spec_lofi.LOFI)]
assert len(CLASSIC)==128
