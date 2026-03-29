import sys
from pathlib import Path
print(f"ARGV: {sys.argv}")
print(f"MAIN: {__name__}")
with open("out_argv.txt", "w") as f:
    f.write(str(sys.argv) + "\n" + str(__name__))
