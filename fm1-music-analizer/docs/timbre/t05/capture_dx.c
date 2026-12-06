/* SPDX-License-Identifier: GPL-3.0-only
 * T05 original harness. Reuses the pinned upstream host functions unchanged. */
#define main upstream_host_main
#include "hostsim.c"
#undef main

int main(int argc, char **argv)
{
    if (argc!=3) return 2;
    const int key=atoi(argv[1]);
    if (key!=36 && key!=43) return 3;
    const uint32_t first=4096, held=22528, count=(88200u+CTL-1)/CTL*CTL;
    const uint32_t vel=96;
    FILE *f=fopen(argv[2],"wb");
    if (!f) return 4;
    host_tracks_init();
    host_preset(&trk[0],0,2); /* FM BASS, author voice. */
    trk[0].p[P_CHOR]=trk[0].p[P_DLY]=trk[0].p[P_REV]=0;
    trk[0].p[P_DIST]=0;
    printf("{\"slot\":2,\"engine\":0,\"sample_rate\":%u,\"block\":%u,\"start_frame\":%u,"
           "\"gate_frames\":%u,\"frames\":%u,\"velocity\":%u,\"chorus_send\":%d,"
           "\"delay_send\":%d,\"reverb_send\":%d,\"drive\":%d,\"master_q12\":%d,"
           "\"voice_mode\":%d,\"amp_env\":[%d,%d,%d,%d]}\n",
           FS, CTL, first, held, count, vel, trk[0].p[P_CHOR], trk[0].p[P_DLY],
           trk[0].p[P_REV], trk[0].p[P_DIST], song.master_q12, trk[0].p[P_VOICE],
           trk[0].p[P_ATK],trk[0].p[P_DEC],trk[0].p[P_SUS],trk[0].p[P_REL]);
    wav_hdr(f,count);
    for (uint32_t t=0;t<count;t+=CTL) {
        int32_t y[CTL*2];
        if (t==first) trk_note_on(&trk[0],(uint32_t)key,vel);
        if (t==first+held) trk_note_off(&trk[0],(uint32_t)key);
        mix_block(y,CTL);
        for (uint32_t i=0;i<CTL;i++) wav_put(f,y[2*i],y[2*i+1]);
    }
    return fclose(f)!=0;
}
