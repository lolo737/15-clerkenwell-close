#!/usr/bin/env python3
"""OPEN ASHLAR cutting-list generator (draft v0.1, module OA-01).

Run it from ~/Downloads:   python3 cutlist.py --bays 5 --storeys 4
Writes cutlist.csv next to the script and prints a summary.
Standard library only. All allowances are DRAFT numbers: replace them
with your fabricator's and engineer's figures before cutting anything.
"""
import argparse, csv, math

p = argparse.ArgumentParser()
p.add_argument("--bays", type=int, default=5, help="number of bays along the facade")
p.add_argument("--storeys", type=int, default=4)
p.add_argument("--section", type=int, default=400, help="post section, mm (square)")
p.add_argument("--height", type=int, default=3000, help="finished post length, mm")
p.add_argument("--end-trim", type=int, default=25, help="extra length per end on the blank, mm")
p.add_argument("--face-trim", type=int, default=10, help="extra per face on the blank, mm")
p.add_argument("--saw-depth", type=int, default=300, help="max blade cutting depth of your bridge saw, mm")
p.add_argument("--density", type=int, default=2400, help="kg/m3 (assumed; use your tested stone)")
p.add_argument("--rate", type=float, default=0.0, help="saw rate m2/h from YOUR fabricator (0 = skip hours)")
a = p.parse_args()

posts_per_line = a.bays + 1
n = posts_per_line * a.storeys
bs = a.section + 2 * a.face_trim          # blank section
bl = a.height + 2 * a.end_trim            # blank length
fin_m3 = (a.section / 1000) ** 2 * a.height / 1000
blk_m3 = (bs / 1000) ** 2 * bl / 1000
fin_kg = fin_m3 * a.density
blk_kg = blk_m3 * a.density
passes = math.ceil(bs / a.saw_depth)      # cuts needed through the blank thickness
# sawn area per post: four long faces of the blank + two end cuts (end cuts are on the section)
area = 4 * (bs / 1000) * (bl / 1000) + 2 * (bs / 1000) ** 2

rows = []
for s in range(1, a.storeys + 1):
    for g in range(1, posts_per_line + 1):
        rows.append({
            "code": "P-%d%02d" % (s, g), "storey": s, "gridline": g,
            "finished_mm": "%dx%dx%d" % (a.section, a.section, a.height),
            "blank_mm": "%dx%dx%d" % (bs, bs, bl),
            "sockets": "2 x D32 x 100 deep (head + foot)",
            "finished_kg": round(fin_kg), "blank_kg": round(blk_kg),
        })
with open("cutlist.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

print("OPEN ASHLAR cutting list, OA-01, DRAFT")
print("  posts                 %d  (%d lines x %d storeys)" % (n, posts_per_line, a.storeys))
print("  finished post         %dx%dx%d mm, %.2f m3, ~%d kg" % (a.section, a.section, a.height, fin_m3, fin_kg))
print("  blank to order        %dx%dx%d mm, %.2f m3, ~%d kg" % (bs, bs, bl, blk_m3, blk_kg))
print("  finished stone total  %.1f m3, ~%.1f t" % (fin_m3 * n, fin_kg * n / 1000))
print("  blank stone total     %.1f m3, ~%.1f t" % (blk_m3 * n, blk_kg * n / 1000))
print("  trimmed off (saw)     %.0f %% of each blank" % (100 * (1 - fin_m3 / blk_m3)))
print("  sockets to bore       %d" % (2 * n))
print("  saw depth check       blank is %d mm thick, blade cuts %d mm deep -> %d pass(es) per cut" % (bs, a.saw_depth, passes))
if passes > 1:
    print("                        (flip the block and cut from both sides, or use a saw/centre with deeper cut)")
print("  sawn area             %.1f m2 per post, %.0f m2 in total" % (area, area * n))
if a.rate > 0:
    print("  saw time at %.1f m2/h  %.0f hours in total (your rate, not mine)" % (a.rate, area * n / a.rate))
print("Wrote cutlist.csv")
