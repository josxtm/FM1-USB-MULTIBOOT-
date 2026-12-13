package com.josxtm.fm1chords;

/** Maps AudioTrack's unsigned cumulative counter to a static-buffer offset. */
public final class PlaybackClock {
 private final int rate;
 private final long length;
 private long origin, last, elapsed;
 public PlaybackClock(int rate,long length){if(rate<=0||length<=0)throw new IllegalArgumentException();this.rate=rate;this.length=length;}
 public void start(long position,int counter){origin=Math.max(0,Math.min(length,position));last=counter&0xffffffffL;elapsed=0;}
 public long frame(int counter){long current=counter&0xffffffffL;long delta=(current-last)&0xffffffffL;last=current;elapsed=Math.min(length,elapsed+delta);return Math.min(length,origin+elapsed);}
 public double seconds(int counter){return frame(counter)/(double)rate;}
}
