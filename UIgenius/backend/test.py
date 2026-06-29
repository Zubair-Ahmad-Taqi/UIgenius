import os
import sys

def print_directory_structure(root_dir, indent=''):
    for item in os.listdir(root_dir):
        full_path = os.path.join(root_dir, item)
        if os.path.isdir(full_path):
            print(f"{indent}[DIR]  {item}")
            print_directory_structure(full_path, indent + '  ')
        else:
            print(f"{indent}[FILE] {item}")

print("== CURRENT WORKING DIRECTORY ==")
print(os.getcwd())

print("\n== SYS.PATH ==")
for p in sys.path:
    print(p)

print("\n== FILE STRUCTURE (from current directory) ==")
print_directory_structure(os.getcwd())

print("\n== SCRIPT FILE LOCATION ==")
print(__file__)
