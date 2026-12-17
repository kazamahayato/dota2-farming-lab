# Contributing / 参与研究

A useful first contribution can be a single reproducible measurement. Please open an issue with a hypothesis, the smallest test that could disprove it and the patch used. Include negative results. 中文或英文均可。欢迎复现实验、纠错和提小范围改动。

| Experiment | Smallest useful comparison | What to measure |
|---|---|---|
| Route vs mechanics / 路线与操作 | Force the recorded target order in mirror122, keep the same attack and Blink controller, compare to free planning. | Gold at 30, 60 and 122 s, first point of divergence, time to first hit, failed plans. |
| Lane playback / 兵线 | Compare the current 1,250-unit handoff against one alternative on the same frame. | Wave meeting coordinates, alive count, HP, gold from the two lane visits. |
| Vision / 视野 | Hide camps until seen, retain last observation and likely spawn time. | Empty visits, missed waves, change in farm GPM. |
| More heroes / 扩展英雄 | Add one hero profile for movement, attack timing and area damage. Start with one camp. | Predicted and actual hit counts, transfer time, and clear time. |
| Larger maps / 全图 | First allow a single additional lane and its camps. Keep combat disabled for the comparison. | Travel, available waves, tower losses, and route stability. |

For replay studies, separate training and evaluation matches, report match and player counts, and keep the denominator visible. For local tests, fix gear, skills, initial resources and horizon. Repeat both policies under comparable conditions. Record script errors, external stacks and illusions. Flag any use of future information. Keep recorded, simulated and model-estimated income in separate columns.

提交时请写清版本、英雄、装备、起止时间、复现步骤和对照组。注明是否包含分身、叠野和视野外资源。请勿上传原始录像、个人资料、凭据、完整控制台日志、游戏资源或无权分享的代码。仅限本地自定义对局。大型改动可先在 Issues 讨论范围。
