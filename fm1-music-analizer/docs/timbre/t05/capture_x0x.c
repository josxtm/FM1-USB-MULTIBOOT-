/* SPDX-License-Identifier: GPL-3.0-only
 * T05 original harness. DSP is compiled unmodified from the pinned upstream tree. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bass303.h"
#include "drum909.h"

enum { FRAMES=88200, FIRST=4410, HELD=22050, BLOCK=128 };
static bass303_t bass;
static drum909_t drums;

static void pots(int drum)
{
    int n = drum ? drum909_nparams(DR_BD) : bass303_nparams();
    printf("{");
    for (int p = 0; p < n; ++p) {
        const x0x_param_t *a = drum ? drum909_param(DR_BD, p) : bass303_param(p);
        printf("%s\"%s\":%d", p ? "," : "", a->name,
               drum ? drum909_get(&drums, DR_BD, p) : bass303_get(&bass, p));
    }
    puts("}");
}

int main(int argc, char **argv)
{
    if (argc != 4 || (strcmp(argv[1],"acid") && strcmp(argv[1],"kick"))) return 2;
    const int drum = !strcmp(argv[1],"kick");
    const int v = atoi(argv[2]);
    if ((drum && v!=65 && v!=100) || (!drum && v!=36 && v!=43)) return 3;
    FILE *f = fopen(argv[3], "wb");
    if (!f) return 4;
    if (drum) {
        drum909_init(&drums);
        /* TECH-R1: upstream dry tap exceeds unity at the default level. Fixed pot,
         * same for both triggers, before the engine renders; no PCM scaling. */
        const x0x_param_t *level=drum909_param(DR_BD,3);
        if (!level || strcmp(level->name,"Level")) { fclose(f); return 6; }
        drum909_set(&drums,DR_BD,3,32);
        drum909_pan_settle(&drums);
    } else {
        bass303_init(&bass);
        bass303_set_lite(&bass, 0);
        bass303_set(&bass,BASS303_CUTOFF,52);
        bass303_set(&bass,BASS303_RESO,92);
        bass303_set(&bass,BASS303_ENVMOD,84);
        bass303_set(&bass,BASS303_DECAY,64);
    }
    pots(drum);
    for (int i=0; i<FRAMES;) {
        int n = FRAMES-i < BLOCK ? FRAMES-i : BLOCK;
        if (i<FIRST && i+n>FIRST) n=FIRST-i;
        if (!drum && i<FIRST+HELD && i+n>FIRST+HELD) n=FIRST+HELD-i;
        if (i==FIRST) {
            if (drum) drum909_trigger(&drums,DR_BD,(float)v/100.0f);
            else bass303_note_on(&bass,v,1,0);
        }
        if (!drum && i==FIRST+HELD) bass303_note_off(&bass);
        float y[BLOCK]={0}, rev[BLOCK]={0}, dly[BLOCK]={0};
        if (drum) drum909_render(&drums,y,rev,dly,n);
        else bass303_render(&bass,y,n);
        if (fwrite(y,sizeof(float),(size_t)n,f)!=(size_t)n) { fclose(f); return 5; }
        i+=n;
    }
    return fclose(f)!=0;
}
