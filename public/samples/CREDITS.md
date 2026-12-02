# 采样来源

只留下能把现有曲谱每个音都用自己的录音、按原速奏完的乐器。对不齐的已从乐器库删除，避免播到一半没有声音。

| 乐器 | 录音 | 许可 |
| --- | --- | --- |
| 钢琴 | Alexander Holm，Salamander Grand Piano（Yamaha C5），经 [tonejs-instruments](https://github.com/nbrosowsky/tonejs-instruments) 抽取，每个音一条 | CC BY 3.0 |
| 洞箫 | Frank Wen，FluidR3 GM 的尺八采样（[midi-js-soundfonts](https://github.com/gleitz/midi-js-soundfonts)），每个音一条。尺八是竖吹竹管，不是洞箫 | MIT |
| 古筝 | 同上，FluidR3 的 Koto（筝）。演奏软件里的古筝通常就是这个通用音色，供试听 | CC BY 3.0 |
| 笛子 | [Hypnotriod](https://freesound.org/people/Hypnotriod/packs/21613/) 的 C 调笛子。实奏约 G4–G6；更低的音由邻近实奏铺出，方便整首试听 | CC0 |

古筝、二胡、竹笛的录音盖不住曲中全部音高。古琴、琵琶没有逐音且音高准确的开源录音。这些都已移除。

另有一批来自本地「古风音乐素材」的录音，不是开源许可，只供本站播放：

| 乐器 | 用了哪些 | 说明 |
| --- | --- | --- |
| 合唱 | Ahhsome Choir，升 A3–A4 中误差不超过十五音分、且能连成一段的录音 | 音域窄，盖不住的曲子不能选 |
| 衬腔 | PAD Samples 里 G3–A4 的同样标准 | 原文件很轻，只提高了响度 |
| 梆子、排鼓、木鱼、大鼓 | 各留一下最清楚的原录音 | 击节，不跟音高 |

音高对不齐、中间缺音，或只是气氛、特效的文件没有收进乐器库。
