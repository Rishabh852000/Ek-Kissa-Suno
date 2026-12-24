B=/c/Users/risha/blender/blender-5.3.1-windows-x64/blender.exe; r(){ timeout 100 $B --gpu-backend opengl -b --factory-startup -P tools3d/crash_clip.py -- output/crash "$@" 2>&1 | grep -E "Error|line |DONE|LOST"; }
r --face --at 1.0,1.05 --samples 10; cp output/crash/test_00.jpg output/crash/fa.jpg; cp output/crash/test_01.jpg output/crash/fb.jpg
r --at $1 --samples 10
cd output/crash && ffmpeg -v error -y -i fa.jpg -i fb.jpg -i test_00.jpg -i test_01.jpg -i test_02.jpg -i test_03.jpg -i test_04.jpg -i test_05.jpg -filter_complex "[0][1][2][3]hstack=4[a];[4][5][6][7]hstack=4[b];[a][b]vstack,scale=2000:-1" -frames:v 1 sheet.jpg
