"""Build the small CPU renderer for local use or the Windows release."""
from pathlib import Path
import subprocess,sys
folder=Path(__file__).resolve().parent
win=sys.platform=='win32'
subprocess.run(['g++','-std=c++17','-O3','-shared',*(['-static'] if win else ['-fPIC']),
                str(folder/'raster.cpp'),'-o',str(folder/('rainy3d.dll' if win else 'rainy3d.so'))],check=True)
