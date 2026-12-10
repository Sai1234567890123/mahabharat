import json
with open(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions\alignment_audit_report.json") as f:
    data = json.load(f)

print(f"{'Expression':<22} {'Scale':<8} {'AuditEye':<9} {'AuditChin':<10} {'AuditCrown':<11} {'Temples':<9} {'CrownBase':<10}")
for d in data:
    name = d["name"]
    scale = d["scale_factor"]
    a = d["argon4_audit"]
    a_eye = a.get("eye_line_y", "-")
    a_chin = a.get("chin_apex_y", "-")
    a_crown = a.get("crown_top_y", "-")
    temples = a.get("temple_to_temple_width", "-")
    c_base = a.get("crown_base_width", "-")
    print(f"{name:<22} {scale:<8.4f} {a_eye:<9} {a_chin:<10} {a_crown:<11} {temples:<9} {c_base:<10}")
