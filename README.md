relay-settings-calculator

Python tool for calculating overcurrent relay trip times and time multiplier settings (TMS) using IEC 60255 inverse-time curves.

Features

• Trip time for standard (SI), very (VI) and extremely inverse (EI) curves
• Secondary to primary pickup conversion from the CT ratio
• TMS needed to reach a target trip time
• Minimum upstream trip time for a chosen grading margin

Usage

Needs Python 3 only, with no extra packages.

python relay_settings.py --fault 4000 --pickup 1 --ct 400/1 --tms 0.1 --curve SI --margin 0.3

Output:

Primary pickup:   400.0 A
Current multiple: 10.00 x pickup
Trip time (SI):   0.297 s
Upstream relay should trip at or after: 0.597 s

To find the TMS for an upstream relay with a 600 A primary pickup:

from relay_settings import required_tms

print(round(required_tms(4000, 600, 0.597, "SI"), 3))  # 0.165

Formula

t = TMS × k / ((I / Is)^α − 1)

Curve	k	α
SI	0.14	0.02
VI	13.5	1
EI	80	2

I is the fault current and Is is the pickup current, both in primary amps.

Limitations

The tool does not model CT saturation, instantaneous elements, relay tolerances or manufacturer-specific curve limits. All example values are fictional.

For education and preliminary checks only. Verify settings against the relay manual and an approved protection study before using them on site.

License

MIT
