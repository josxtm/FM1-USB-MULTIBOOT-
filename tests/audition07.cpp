#include "audition07.hpp"
#include <cassert>
#include <cstdio>
int main(){using lab::auditionAllowed;assert(auditionAllowed(672000,0,0,480)==480);assert(auditionAllowed(672000,671900,13000000000LL,480)==100);assert(auditionAllowed(672000,672000,13000000000LL,480)==0);assert(auditionAllowed(672000,100,14500000000LL,480)==0);assert(auditionAllowed(672000,100,14500000001LL,480)==0);puts("PASS audible cap 672000 programme frames (14s), 14.5s wall deadline, partial callback");}
