SHELL := /bin/bash
.SHELLFLAGS := -eo pipefail -c
.PHONY: all cad check film
all: film
cad: build/fang.bin build/drawing.txt mechanical/FANG-V1-3D.dxf
mechanical/FANG-V1-3D.dxf: build/fang.bin mechanical/mesh_dxf.py
	python mechanical/mesh_dxf.py
build/fang.bin: mechanical/assembly.py mechanical/form.py
	python mechanical/assembly.py
build/drawing.txt: mechanical/drawing.py mechanical/form.py
	python mechanical/drawing.py
build/profile: firmware/src/main.cpp firmware/src/profile.hpp
	mkdir -p build
	$(CXX) -std=c++17 -Wall -Wextra -Werror firmware/src/main.cpp -o build/profile
.PHONY: protocol
protocol: build/profile
	python software/check_profile.py
check: cad protocol
	python mechanical/check.py
build/render: film/render.cpp film/graphics.h film/scene.h film/titles.h
	mkdir -p build
	$(CXX) -std=c++17 -ffast-math -march=native -fopenmp -O3 film/render.cpp -l:libcairo.so.2 -o build/render
build/picture.mp4: build/render build/fang.bin build/drawing.txt
	build/render 1620 movie | ffmpeg -y -hide_banner -loglevel error -f rawvideo -pixel_format rgb24 -video_size 1620x2880 -framerate 30 -i - -vf "scale=1080:1920:flags=lanczos:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -threads 6 -preset fast -crf 15 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 $@
build/score.wav: film/score.py
	mkdir -p build
	python film/score.py
film: build/picture.mp4 build/score.wav
	mkdir -p deliverables
	ffmpeg -y -hide_banner -loglevel error -i build/picture.mp4 -i build/score.wav -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -metadata title="Elitedom FANG V1 | Inside the mouse" deliverables/ELITEDOM-FANG-V1.mp4
