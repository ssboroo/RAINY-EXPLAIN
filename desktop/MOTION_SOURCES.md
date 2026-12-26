# Motion and video sources

RAINY EXPLAIN keeps its existing Motion Canvas, HyperFrames, GiveMotion, Manim, Code2Video, Cinetic, and Canvas pipeline. Candidate repositories were evaluated for engines, motion primitives, and HTML-to-video techniques.

| Repository | License | Decision |
| --- | --- | --- |
| [bikinmotion/bloodmotion](https://github.com/bikinmotion/bloodmotion) | No license file; GitHub license metadata is empty | Skipped. Unlicensed code was not copied or vendored. |
| [yudi1999/omnimotion-studio](https://github.com/yudi1999/omnimotion-studio) | MIT | Adapted kinetic caption timing and progress treatment into the Canvas renderer. Remotion runtime was not added. |
| [OxFrancesco/blotion](https://github.com/OxFrancesco/blotion) | MIT | Adapted spring settle timing. The Blood/Debian renderer was not vendored. |
| [rahulloyal/saas-motion-video-skill](https://github.com/rahulloyal/saas-motion-video-skill) | MIT | Adapted camera settle / anticipation timing. Remotion templates and scraped-brand pipeline were not added. |
| [xexel-dev/code2video](https://github.com/xexel-dev/code2video) | MIT | Skipped as a product engine. It is an iOS/Android Remotion player, while RAINY already ships the Show Lab Code2Video + Manim path. |
| [ozgurneo/ManimCpp](https://github.com/ozgurneo/ManimCpp) | MIT | Skipped as a bundled engine. RAINY already renders Manim Community scenes; a second native editor would duplicate the Windows runtime. |
| [Jiecl-ai/html-to-video](https://github.com/Jiecl-ai/html-to-video) | MIT | Adapted caption/timeline padding checks. HyperFrames is already the HTML renderer. |

Adapted helpers live in `desktop/motion_kit.py` and the Canvas settle curve in `desktop/web/draw.js`. MIT notices for the source projects remain with those upstream repositories.
