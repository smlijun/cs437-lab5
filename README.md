# CS437 Lab 5: IoT Weather Balloon

Jongseong Kim (jk142), Dongjun Kim (dongjun6)

| File | What it does |
|---|---|
| `program1_wind_map.py` | Step 1a: wind direction map -> `wind_map.png` |
| `program2_predict.py` | Step 1b: fall-down location at t = 10800 s (degree-2 polyfit) |
| `models_compare.py` | Step 1b extra credit: compares 5 prediction models -> `models_compare.png` |
| `wspr_encode.py` | Step 2: WSPR callsign and location + 30 dBm encoding |
| `gps_data.csv` | GPS data provided with the lab |

Run with Python 3 (numpy, matplotlib):

```
python program1_wind_map.py
python program2_predict.py
python models_compare.py
python wspr_encode.py
```

Results: predicted location (42.041320, -87.494398), callsign JK9DJ -> 8452013, location + 30 dBm -> 11DD9E.
