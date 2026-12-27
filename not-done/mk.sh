gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC engine.c -o libnd.so -lm 2>&1 | grep -E "error" ; true
