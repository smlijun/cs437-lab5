import math
from program2_predict import load_gps, predict_fall_location

CALLSIGN = "JK9DJ"
POWER_DBM = 30


def char_code(ch, pos):
    if ch == " ":
        return 36 if pos < 3 else 26
    if ch.isdigit():
        return int(ch)
    if pos < 3:
        return ord(ch) - ord("A") + 10
    return ord(ch) - ord("A")


def encode_callsign(callsign):
    cs = callsign.upper()
    if not cs[2].isdigit():
        cs = " " + cs
    cs = cs.ljust(6)
    c = [char_code(ch, i) for i, ch in enumerate(cs)]
    n = ((((c[0] * 36 + c[1]) * 10 + c[2]) * 27 + c[3]) * 27 + c[4]) * 27 + c[5]
    return c, n


def float8(x):
    e = math.floor(math.log2(x))
    mant = int((x / 2 ** e - 1) * 8)
    return "0" + format(e + 8, "04b") + format(mant, "03b")


def encode_location(dlat, dlon, power=POWER_DBM):
    bits = "0" + float8(dlat)[1:] + float8(dlon)[1:] + format(power, "07b")
    return bits, format(int(bits, 2), "06X")


def main():
    codes, n = encode_callsign("WB1UI")
    print(f"check WB1UI: {codes} -> {n:X}")
    print(f"check [0.4, 1.1]: {encode_location(0.4, 1.1)}")

    codes, n = encode_callsign(CALLSIGN)
    print(f"\ncallsign {CALLSIGN}: {codes} -> {n} -> {n:X}")

    t, lat, lon = load_gps("gps_data.csv")
    plat, plon = predict_fall_location("gps_data.csv", 10800)
    dlat, dlon = abs(plat - lat[0]), abs(plon - lon[0])
    bits, hx = encode_location(dlat, dlon)
    print(f"predicted ({plat:.6f}, {plon:.6f}), diff [{dlat:.6f}, {dlon:.6f}]")
    print(f"lat {float8(dlat)}  lon {float8(dlon)}")
    print(f"22 bits {bits} -> {hx}")


if __name__ == "__main__":
    main()
