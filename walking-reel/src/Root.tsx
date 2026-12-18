import {Composition} from 'remotion';
import {M1Reel} from './m1/Reel';
import {M1_FRAMES} from './m1/config';
import {M2Reel} from './m2/Reel';
import {Ad6Reel} from './ad6/Reel';
import {D4Reel} from './d4/Reel';
import {DahiReel} from './dahi/Reel';
import {DahiWide, DAHIW_FRAMES} from './dahiw/Reel';
import {EpgReel, EPG_FRAMES} from './epg/Reel';
import {CheeseReel, CHEESE_FRAMES} from './cheese/Reel';
import {PriyaReel, PRIYA_FRAMES} from './priya/Reel';
import {PriyaV2, V2_FRAMES} from './priya/V2';
import {VarunaReel, VARUNA_FRAMES} from './varuna/Reel';
import {RuchikaReel, RUCHIKA_FRAMES} from './ruchika/Reel';
import {Landing, LANDING_FRAMES} from './landing/Landing';
import {PriyaBaMock} from './priya/BaMock';
import {BoardMock} from './choc/boardMock';
import {ChocMock} from './choc/chocMock';
import {DahiMock} from './dahiw/Mock';
import {DahiMock2} from './dahiw/Mock2';
import {Dahi916Mock} from './dahi/Mock';
import {ChocReel} from './choc/Reel';
import {LpReel, LP_FRAMES} from './lp/Reel';
import {CHOC_FRAMES} from './choc/config';
import {DAHI_FRAMES} from './dahi/config';
import {D4_FRAMES} from './d4/config';
import {LeakClip} from './ads/extras';
import {AD6_FRAMES} from './ad6/config';
import {Ad7Reel} from './ad7/Reel';
import {AD7_FRAMES} from './ad7/config';
import {Ad8Reel} from './ad8/Reel';
import {AD8_FRAMES} from './ad8/config';
import {M2_FRAMES} from './m2/config';
import {WalkingReel} from './WalkingReel';
import {ExplainerReel} from './explainer/ExplainerReel';
import {Reel2} from './reel2/Reel2';
import {DURATION_FRAMES_2} from './reel2/timeline';
import {KneeReel} from './knee/Reel';
import {KNEE_FRAMES} from './knee/config';
import {SabudanaReel} from './sabudana/Reel';
import {SABUDANA_FRAMES} from './sabudana/config';
import {SleepReel} from './sleep/Reel';
import {V4Reel} from './v4/Reel';
import {V4_FRAMES} from './v4/config';
import {V4bReel} from './v4/Reel2';
import {V4B_FRAMES} from './v4/config2';
import {V5Reel} from './v5/Reel';
import {V5_FRAMES} from './v5/config';
import {V6Reel} from './v6/Reel';
import {V6_FRAMES} from './v6/config';
import {V7Reel} from './v7/Reel';
import {V7_FRAMES} from './v7/config';
import {PhoneReel} from './v7b/Reel';
import {PHONE_FRAMES} from './v7b/config';
import {V8Reel} from './v8/Reel';
import {V8_FRAMES} from './v8/config';
import {V9Reel} from './v9/Reel';
import {V9_FRAMES} from './v9/config';
import {V10Reel} from './v10/Reel';
import {V10_FRAMES} from './v10/config';
import {V11Reel} from './v11/Reel';
import {V11_FRAMES} from './v11/config';
import {V12Reel} from './v12/Reel';
import {V12_FRAMES} from './v12/config';
import {V13Reel} from './v13/Reel';
import {V13_FRAMES} from './v13/config';
import {V14Reel} from './v14/Reel';
import {V14_FRAMES} from './v14/config';
import {V15Reel} from './v15/Reel';
import {V15_FRAMES} from './v15/config';
import {SLEEP_FRAMES} from './sleep/config';
import {DURATION_FRAMES, FPS, HEIGHT, WIDTH} from './theme';

export const Root: React.FC = () => {
  return (
    <>
    <Composition id="SleepHour" component={V15Reel} durationInFrames={V15_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="DeskDay" component={V14Reel} durationInFrames={V14_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="BloodTests" component={M1Reel} durationInFrames={M1_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="BreakfastSwaps" component={M2Reel} durationInFrames={M2_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="LeakClip" component={LeakClip} durationInFrames={34} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{seed: 0}} />
    <Composition id="Landing" component={Landing} durationInFrames={LANDING_FRAMES} fps={FPS} width={1920} height={1080} defaultProps={{layer: 'all' as const}} />
    <Composition id="LandingPage" component={LpReel} durationInFrames={LP_FRAMES} fps={FPS} width={1920} height={1080} />
    <Composition id="DarkChocolate" component={ChocReel} durationInFrames={CHOC_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="ChocMock" component={ChocMock} durationInFrames={1} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{v: 's1'}} />
    <Composition id="BoardMock" component={BoardMock} durationInFrames={1} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{v: 'A'}} />
    <Composition id="DahiMock" component={DahiMock} durationInFrames={1} fps={FPS} width={1920} height={1080} defaultProps={{v: 'a'}} />
    <Composition id="DahiMock2" component={DahiMock2} durationInFrames={1} fps={FPS} width={1920} height={1080} defaultProps={{v: 'w1'}} />
    <Composition id="Dahi916Mock" component={Dahi916Mock} durationInFrames={1} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{v: 'h1'}} />
    <Composition id="PriyaBaMock" component={PriyaBaMock} durationInFrames={1} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{v: 'a'}} />
    <Composition id="PriyaReel" component={PriyaReel} durationInFrames={PRIYA_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="PriyaV2" component={PriyaV2} durationInFrames={V2_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="Varuna" component={VarunaReel} durationInFrames={VARUNA_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="Ruchika" component={RuchikaReel} durationInFrames={RUCHIKA_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="CheeseReel" component={CheeseReel} durationInFrames={CHEESE_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="EpgReel" component={EpgReel} durationInFrames={EPG_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="DahiWide" component={DahiWide} durationInFrames={DAHIW_FRAMES} fps={FPS} width={1920} height={1080} />
    <Composition id="DahiReel" component={DahiReel} durationInFrames={DAHI_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="SkinnyFat" component={D4Reel} durationInFrames={D4_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="AdCoachA" component={Ad6Reel} durationInFrames={AD6_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="AdCoachB" component={Ad7Reel} durationInFrames={AD7_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="AdTransformation" component={Ad8Reel} durationInFrames={AD8_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="OneChange" component={V13Reel} durationInFrames={V13_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="SplitWeek" component={V12Reel} durationInFrames={V12_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="RiceWater" component={V11Reel} durationInFrames={V11_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="MithaiBox" component={V10Reel} durationInFrames={V10_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="CheckIn" component={V9Reel} durationInFrames={V9_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="TravelReel" component={V8Reel} durationInFrames={V8_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="SnackPhone" component={PhoneReel} durationInFrames={PHONE_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="SnackReel" component={V7Reel} durationInFrames={V7_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="CardioReel" component={V6Reel} durationInFrames={V6_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="BusyTips" component={V5Reel} durationInFrames={V5_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="BusyWomen2" component={V4bReel} durationInFrames={V4B_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="BusyWomen" component={V4Reel} durationInFrames={V4_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="Sleep" component={SleepReel} durationInFrames={SLEEP_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="Sabudana" component={SabudanaReel} durationInFrames={SABUDANA_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="Knee" component={KneeReel} durationInFrames={KNEE_FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="Reel2" component={Reel2} durationInFrames={DURATION_FRAMES_2} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition
      id="ExplainerReel"
      component={ExplainerReel}
      durationInFrames={DURATION_FRAMES}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
    />
    <Composition
      id="WalkingReel"
      component={WalkingReel}
      durationInFrames={DURATION_FRAMES}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
    />
    </>
  );
};
