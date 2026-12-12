// SPDX-License-Identifier: GPL-3.0-only
import {decodeFL,decodeInfo,decodeTrack,decodeDump,decodeChanged} from './felucca-fl.mjs';
export class FeluccaState {
  constructor(){this.reset();}
  reset(){this.info=null;this.track=null;this.dump=null;this.revision=0;}
  accept(frame){
    const {command}=decodeFL(frame);
    switch(command){
      case 1: {const info=decodeInfo(frame);this.reset();this.info=info;break;}
      case 27: {const track=decodeTrack(frame);this.dump=null;this.track=track;break;}
      case 4: {
        if(!this.info||!this.track) throw Error('INFO and TRACK required');
        const dump=decodeDump(frame,this.info.parameterCount,this.info.globalCount);
        const selected=this.track.tracks[this.track.selected];
        if(dump.engine!==selected.engine||dump.preset!==selected.preset) {this.dump=null;throw Error('Selected track changed');}
        this.dump=dump;break;
      }
      // Pushes may race a snapshot. Invalidate rather than infer ordering.
      case 23: decodeChanged(frame);this.dump=null;break;
      case 24: case 26: case 32: this.dump=null;this.track=null;break;
      default:return false;
    }
    this.revision++;return true;
  }
  snapshot(){return structuredClone({info:this.info,track:this.track,dump:this.dump,revision:this.revision,parameterSnapshotKnown:!!(this.info&&this.track&&this.dump),physicalScreenKnown:false});}
}
