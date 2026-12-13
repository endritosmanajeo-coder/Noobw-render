import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
export const PROPS: Props = {};
export const TAKES: Take[] = [{name: 'line', why: 'cast lineup', keys: [K(0, (((()=>{try{return (require('remotion').getInputProps() as any).only}catch{return null}})()) ? ['pos:0,0.95,10,0.95'] : ['pos:0,1.0,9.6,2.0']), 'FS', 10, 4, 44, {push: 1.0})]}];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
