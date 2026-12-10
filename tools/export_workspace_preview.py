src_html = r"c:\Users\dharm\OneDrive\Desktop\claude projects\mahabharat-preproduction\world\concepts\expansion\preview.html"
dst_html = r"c:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preview_concepts_55.html"
exp_dir = "file:///c:/Users/dharm/OneDrive/Desktop/claude%20projects/mahabharat-preproduction/world/concepts/expansion"

content = open(src_html, "r", encoding="utf-8").read()
content = content.replace("sources/src_", f"{exp_dir}/sources/src_")
content = content.replace('"exp_', f'"{exp_dir}/exp_')
content = content.replace('"contact_sheet.jpg"', f'"{exp_dir}/contact_sheet.jpg"')

open(dst_html, "w", encoding="utf-8").write(content)
print("Workspace preview successfully written to:", dst_html)
