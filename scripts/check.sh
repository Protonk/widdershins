#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 scripts/check_pins.py
python3 -m unittest discover -s tests -v
python3 papers/back-where/figures.py
python3 papers/when-again/draw.py
sh scripts/build_view.sh
(
    cd .build/formal
    export LEAN_NUM_THREADS="${LEAN_NUM_THREADS:-3}"
    # A large import closure can exceed the default macOS soft descriptor limit.
    soft=$(ulimit -Sn)
    hard=$(ulimit -Hn)
    if [ "$soft" != unlimited ] && [ "$soft" -lt 16384 ]; then
        if [ "$hard" = unlimited ] || [ "$hard" -ge 16384 ]; then ulimit -Sn 16384; fi
    fi
    lean --version | python3 -c 'import sys; s=sys.stdin.read(); print(s.strip()); sys.exit("version 4.33.1," not in s)'
    # The frozen carry clock declares its own Mathlib prerequisites.
    clock_imports=$(awk '$1 == "import" && $2 ~ /^Mathlib[.]/ {print $2}' ../upstream/landfall/formal/Arithmetic/CarryClock.lean)
    lake exe cache get Mathlib.Analysis.SpecialFunctions.Log.Base Mathlib.Analysis.SpecialFunctions.Pow.Real \
        Mathlib.Data.Complex.Basic Mathlib.Data.ZMod.Basic Mathlib.Data.List.Induction Mathlib.Data.Fintype.Card Mathlib.Data.Fintype.Prod Mathlib.Data.Rat.Defs Mathlib.Data.Rat.Floor Mathlib.Data.Real.Basic \
        Mathlib.Algebra.BigOperators.Ring.Nat Mathlib.Algebra.GCDMonoid.Finset Mathlib.Algebra.Order.Archimedean.Basic Mathlib.Data.Nat.Factorization.Basic \
        Mathlib.NumberTheory.Harmonic.Defs Mathlib.Order.Fin.Basic Mathlib.Tactic.FieldSimp \
        Mathlib.Tactic.FinCases Mathlib.Tactic.Linarith Mathlib.Tactic.NormNum Mathlib.Tactic.Positivity \
        Mathlib.Tactic.Ring $clock_imports
    python3 ../../scripts/check_pins.py --resolved
    lake --wfail build Widdershins Clients
    # Each replay gets its own process so large imported environments are released.
    lake env sh -ec 'for module do leanchecker -v "$module"; done' sh \
        Widdershins.Observation Widdershins.Returns Widdershins.Seating Widdershins.Landfall \
        Widdershins.Wheel Widdershins.Completion Widdershins.Grid Widdershins.Home Widdershins.CarriedMark \
        Clients.Observation Clients.Seating Clients.Carry Clients.Wheel Clients.Grid Clients.Home Clients.CarriedMark \
        Widdershins.CreditSession Widdershins.HarmonicSession Widdershins.ReciprocalBlock \
        Widdershins.HarmonicCells Widdershins.HarmonicHome Widdershins.HarmonicVisits \
        Widdershins.HarmonicWire Clients.Predetermined Widdershins.Closure Clients.Closure \
        Widdershins.Tiles Widdershins.Spokes Clients.Tiles \
        Widdershins.ClosedHarmonic Widdershins.ClosedGrid Clients.ClosedHarmonic \
        Widdershins.Dial Widdershins.Counting Clients.Dial Clients.DialPauses Clients.Coin \
        Arithmetic.CarryClock Arithmetic.CarryCells
)
python3 scripts/check_links.py
