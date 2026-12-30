"""Overcurrent relay (51) calculations using IEC 60255 inverse-time curves.

Trip time:  t = TMS * k / ((I / Is) ** alpha - 1)

For education and preliminary checks only. Verify all settings against the
relay manual and an approved protection study before using them on site.
"""

import argparse

# Curve name: (k, alpha)
CURVES = {
    "SI": (0.14, 0.02),  # Standard inverse
    "VI": (13.5, 1.0),   # Very inverse
    "EI": (80.0, 2.0),   # Extremely inverse
}


def _base_time(fault_current, pickup_current, curve):
    """Return the trip time in seconds at TMS = 1. Currents in primary amps."""
    if curve not in CURVES:
        raise ValueError(f"Unknown curve '{curve}'. Use one of: {', '.join(CURVES)}")
    if fault_current <= 0 or pickup_current <= 0:
        raise ValueError("Currents must be greater than zero")
    if fault_current <= pickup_current:
        raise ValueError("Fault current must be above pickup, or the relay will not trip")
    k, alpha = CURVES[curve]
    return k / ((fault_current / pickup_current) ** alpha - 1)


def pickup_primary(pickup_secondary, ct_primary, ct_secondary):
    """Convert a secondary pickup setting (A) to primary amps."""
    if min(pickup_secondary, ct_primary, ct_secondary) <= 0:
        raise ValueError("Pickup and CT ratings must be greater than zero")
    return pickup_secondary * ct_primary / ct_secondary


def trip_time(fault_current, pickup_current, tms, curve="SI"):
    """Return the relay trip time in seconds. Currents in primary amps."""
    if tms <= 0:
        raise ValueError("TMS must be greater than zero")
    return tms * _base_time(fault_current, pickup_current, curve)


def required_tms(fault_current, pickup_current, target_time, curve="SI"):
    """Return the TMS that gives target_time (s) at the given fault current."""
    if target_time <= 0:
        raise ValueError("Target time must be greater than zero")
    return target_time / _base_time(fault_current, pickup_current, curve)


def main():
    parser = argparse.ArgumentParser(description="IEC overcurrent relay trip time")
    parser.add_argument("--fault", type=float, required=True, help="fault current, primary A")
    parser.add_argument("--pickup", type=float, required=True, help="pickup setting, secondary A")
    parser.add_argument("--ct", required=True, help="CT ratio, e.g. 400/1")
    parser.add_argument("--tms", type=float, required=True, help="time multiplier setting")
    parser.add_argument("--curve", choices=CURVES, default="SI", help="curve type (default: SI)")
    parser.add_argument("--margin", type=float,
                        help="grading margin in s; also gives the time an upstream relay needs")
    args = parser.parse_args()

    try:
        ct_primary, ct_secondary = (float(x) for x in args.ct.split("/"))
    except ValueError:
        parser.error("--ct must look like 400/1")
    if args.margin is not None and args.margin <= 0:
        parser.error("--margin must be greater than zero")

    try:
        pickup = pickup_primary(args.pickup, ct_primary, ct_secondary)
        time = trip_time(args.fault, pickup, args.tms, args.curve)
    except ValueError as error:
        parser.error(str(error))

    print(f"Primary pickup:   {pickup:.1f} A")
    print(f"Current multiple: {args.fault / pickup:.2f} x pickup")
    print(f"Trip time ({args.curve}):   {time:.3f} s")
    if args.margin is not None:
        print(f"Upstream relay should trip at or after: {time + args.margin:.3f} s")


if __name__ == "__main__":
    main()
