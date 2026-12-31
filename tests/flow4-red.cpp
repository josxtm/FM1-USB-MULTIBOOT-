#include "../engine/rack.hpp"
#include <cstdio>
int main(){if(lab::Tracks<32){fprintf(stderr,"FAIL 32 instrumentos: capacidad anterior %d\n",lab::Tracks);return 1;}return 0;}
