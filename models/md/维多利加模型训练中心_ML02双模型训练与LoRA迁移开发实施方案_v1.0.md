# 维多利加专属模型训练中心｜ML02 双模型训练与 LoRA 迁移开发实施方案 v1.0

- 日期：2026-12-22
- 交付对象：维多利加模型训练｜ML02 技术可行性验证开发
- 状态：独立研究交付稿，待总控复核与实施授权；不是模型运行票。
- 项目：D:\维多利加模型训练（独立于维多利加 Rel 第六阶段）
- 依据：原总体实施方案 v1.1、ML02 实施方案、D2.1 交付记录、Qwen4 双模型同源性与 LoRA 迁移专项研究 R01–R08，以及 GPT-6.2 Astra Ultra 接续研究和实施复核。
- 当前检查点：ML01 整体验收通过；ML02 D0、D1 已通过本人验收；D2 授权范围内开发已完成，技术验收尚未通过；D3–D6 未放行。

> 本方案仅深化既定双模型路线，不替换原总体方案、不引入单模型路线、不视为模型下载、加载、训练、转换、部署、GPU 占用或切换服务的授权。历史同源仍未证明，不降低 X12 等原有门槛。

## 1. 项目目标及简单说明

让第一个 Qwen4 学习维多利加的性格、思维方法和价值观，将真正学到的能力以 LoRA 权重增量保存，再准确写入第二个 Qwen4 对应的权重位置，最终使用 Basalt 运行。ML02 先用非敏感虚构规则证明技术链可用，并非正式人格训练（ML07 以后才执行）。

流程：

~~~
Unsloth Qwen4 UD-Q4_K_XL（训练底座 G0）
   ↓ 保持底座冻结，10 个 QSA 层、40 个投影 LoRA
适配器 A/B + 原精度配置（挂载后为 G1）
   ↓ 只合入同坐标的 40 个 BF16 权重
RadixArk Qwen4 NVFP4 独立副本
   ↓ Basalt RTX40 同版本、同参数转换
N0：未合入、原样 RadixArk 重建的对照包
N1：同一 RadixArk 合入增量后的候选包
   ↓ 同输入独立对照、实际加载、连续聊天与回退
ML02 本人技术验收
   ↓ 后续才研究 ML03–ML10、正式人格数据与训练
~~~

### 1.1 五个实验对象，不能混淆

| 标识 | 对象 | 用途 |
|---|---|---|
| O | 用户原有 Basalt 包 | 外部体验基准及安全回退目标 |
| G0 | 固定 Unsloth GGUF 不挂 LoRA | 训练前能力 |
| G1 | G0 挂载真实、可重载的 LoRA | 训练后能力 |
| N0 | RadixArk 原样、无增量，按本次转换方案打包 | 部署端对照 |
| N1 | 同一 RadixArk，仅允许 40 项明确增量，同法打包 | 部署候选 |

G1−G0 证明训练端学习；N1−N0 证明交付端保留；N0−O 只解释底座和打包差异，N1−O 是最终使用体验参考。现成 O 不能直接代替 N0：Basalt 公开构建记录说明，其主模型来自官方 BF16 独立量化，RadixArk 提供的是 DFlash 2 草稿模型等配套。若用 O 作为迁移前实验对照，将无法区分 LoRA 与不同量化方法。

来源：[Basalt 原包构建记录](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/docs/model-file/qwen4-35b-a3b.md)。

### 1.2 证据等级

- **公开已核**：公开源码、版本、模型索引、转换接口、训练支持范围、映射和矩阵逻辑。
- **实施候选**：本方案的参数选择、伪代码、资源策略和具体测试设计，需符合原冻结规则。
- **必须本机验证**：实际依赖组合、词表/模板、真实 batch、真实权重坐标、GPU/RAM/SSD 峰值、实际恢复、转换及实际输出质量。
- 权重同名不等于原始同源；能成功加载不等于正确迁移；文件摘要变化不等于模型读到增量；训练 loss 下降不等于人格改善；回退成功不等于技术路线通过。

## 2. 固定技术和模型版本

| 对象 | 固定版本/修订 |
|---|---|
| 训练底座 | unsloth/Qwen4-35B-A3B-GGUF @ 3260a77d6f04ad2a5b227b1915b6a1d148140fad，仅 UD-Q4_K_XL |
| 合并底座 | RadixArk/Qwen4-35B-A3B-NVFP4 @ b5e5f103d0413640b83981af5b9cb932fd0e6d53 |
| 官方 Qwen 对照 | Qwen/Qwen4-35B-A3B @ c93e56b88723044caa5fb44d752795e41f7a0cc8（不是首次转换来源证明） |
| Unsloth | 2d37cab6f732e8c971e98616f64cfb6abe684e9c |
| Unsloth Zoo | d0ed294196d863e9433370fb9bd8045a0e4f45af |
| Basalt RTX40 | v0.3.14 / b64b811f750f4ad9aba65f0fd48725cdb9dc789b |

固定公开清单：

- [Unsloth 两个 GGUF 分片](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad/UD-Q4_K_XL)
- [RadixArk 11片及配套](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4/tree/b5e5f103d0413640b83981af5b9cb932fd0e6d53)
- [官方 Qwen 固定修订](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/c93e56b88723044caa5fb44d752795e41f7a0cc8)
- [Unsloth 固定代码](https://github.com/unslothai/unsloth/tree/2d37cab6f732e8c971e98616f64cfb6abe684e9c)
- [Zoo 固定代码](https://github.com/unslothai/unsloth-zoo/tree/d0ed294196d863e9433370fb9bd8045a0e4f45af)
- [Basalt 固定代码](https://github.com/FahadAlAlawi/Basalt-RTX40/tree/b64b811f750f4ad9aba65f0fd48725cdb9dc789b)

分别绑定来源文件、工具源码、实际二进制与配置。不要自动改用 main、latest、其他量化、另一个 Basalt 版本。若必需版本未装或不兼容，先报缺口，并在相应权限范围内建立训练中心独立环境。不得升级当前已验收的 ML01（Python 3.15.2）或改动 Rel 的 Python、CUDA、驱动、PATH。

## 3. 技术架构与 19 个页面

沿用已验收的 ML01：Vue3/TypeScript 页面、统一 HTTP API/SSE 状态、FastAPI 本地控制服务、SQLite 任务账本、资源/独占时段、任务暂停/保存退出/恢复、让行、本人接管。ML02 仅实现自身训练验证职责及必要接线，不建立第二套调度、持久化、审批或服务管理框架，不新增第 20 页。

| 页面 | 本次职责 |
|---|---|
| UI01 工作台 | D2–D6 真实进度、阻塞与下一步；研究完成不显示为训练完成 |
| UI02 原作阅读 | 业务锁，不读取原作 |
| UI03 人格提取 | 业务锁 |
| UI04 人格档案 | 业务锁 |
| UI05 证据管理 | 业务锁 |
| UI06 审核中心 | 业务锁 |
| UI07 数据制作 | 业务锁，不生成正式训练数据 |
| UI08 数据版本 | 只读本次技术样本版本、训练与留出隔离及身份 |
| UI09 训练控制台 | 已批准参数、精确 40 模块、训练任务 |
| UI10 训练监控 | 真正的资源峰值、进度、检查点及失败类别 |
| UI11 重新量化 | 副本合入、同法 N0/N1 打包、目标投影读回 |
| UI12 模型实验室 | G0/G1、N0/N1 分开对照，O 单列 |
| UI13 版本管理 | 绑定底座、适配器、候选、回退目标，不覆盖 O |
| UI14 系统设置 | 独立目录、环境、设备及权限，复用 ML01 |
| UI15 纯模型体验 | 通过相应授权前保持锁定 |
| UI16 人格增强体验 | 同上 |
| UI17 完整 Rel 体验 | 不擅自接入 Rel 或读私库 |
| UI18 技术可行性验证中心 | 阶段 V0–V7 的证据与判据，来源、数值、实推、质量、恢复分开 |
| UI19 自主推进与交接中心 | 复用 ML01 接管、让行、恢复、状态和交接 |

九个页面（UI01、09–14、18–19）直接参与，UI08 只读清单，其他保持业务锁。D0/D1 已验收结果不得因页面新增业务而被重新定义；D2 隔离演练若缺少预案本是正常，不应误报“ML02 协议不兼容”。核既有 UI18/UI19 状态及原真实禁用语义，不放宽前置条件。

## 4. 分阶段实施总表

| 阶段 | 原对应步骤 | 输入与实现 | 输出及通过条件 |
|---|---|---|---|
| D2 | V0–V1 | 来源、环境、实验判据、输入编码、目标白名单、无权重反例 | X12 裁决、预算与编码规约冻结；止于未获授权范围 |
| D3 | V2–V3 | 获准真权重映射、合成增量反例、原样 N0 构建 | 40/40 实际映射，N0 实际加载及最小推理 |
| D4 | V4–V5 | 最小虚构规则试训，原精度适配器保存和断点恢复 | G0/G1 可区分学习效果，恢复、资源结果 |
| D5 | V6–V7 | 40 项副本合入，同法 N1 打包，实际推理、回退 | 数值和调用链证据，N0/N1 可区分迁移，恢复 O |
| D6 | 本人技术验收 | 本人自主选择候选、新对话与回退 | 本人审签、后续阶段另行授权 |

本文不自动授予 D2 改动、D3 下载转换或推理、D4 试训、D5 合并与真实推理、D6 上线权。总控可按原机制逐阶段放行。

## 5. D2（V0–V1）详细实现——不必加载模型

### 5.1 同源是独立判据 X12

已有依据：官方 13 个公开修订的 33 片权重摘要只有两组，2026-12-07 更新集中第31–33片；官方声明主干未变化。官方与 RadixArk 排除压缩专家与 PLE 分片后 1258 个张量名集合相等，包括约定 40 项；RadixArk 首发说明 attention 保留 BF16；Unsloth 与 RadixArk 首发公开早期模板一致。这些是强支持，但不是首次输入的绑定证明。

关键缺口：RadixArk 后续提交 b5e5f103… 的同步范围是 MTP、tokenizer 等，不代表首次量化的主干来源；ModelOpt 56e8d564… 为量化工具版本；Unsloth MTP graft 和同仓 BF16/校准文件也不能倒推首次转换输入。两种不同量化编码无法唯一恢复原 BF16。不要用反量化近似相似或相同文件名、相同形状、同一家族作为严格同源凭证。

给开发者的三档记录：

1. 历史同源：双方首次构建记录分别绑定本次固定输出和同一官方输入修订/原始分片完整摘要。若不同修订但原始分片摘要全同，也可证明权重输入相同，配套和转换器仍需分别核对。
2. 目标同源：双方实际首次转换前且绑定到本次产物的 40 项原 BF16，在同逻辑坐标、规范字节序、名称/形状/Dtype 下摘要全部一致。仅证明这 40 项，不扩大至全部模型。
3. 技术兼容：历史证据缺失，通过真实坐标、数值、重打包和行为对照验证兼容。不得把兼容写为同源。

若拿不到原构建输入记录，不要猜。如果 X12 原门槛要求历史同源或目标同源，停在 D2 并报缺失证据；是否允许以有条件的真实兼容性实验代替，须独立裁决。本文不修改 X12，不得自动放行。

证据：[RadixArk 首发](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4/commit/7d83fac3c8f038eebf69d6373e332853fb5001a7)；[后续同步范围](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4/commit/b5e5f103d0413640b83981af5b9cb932fd0e6d53)；[Unsloth MTP 更新](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/blob/3260a77d6f04ad2a5b227b1915b6a1d148140fad/MTP/graft_mtp.py)。

### 5.2 独立环境、磁盘与算力

现有设备 RTX 4080 Laptop 12GB（Ada sm_89）、32GB 主存；公开 Unsloth GGUF 训练指南给出 8GB 显存、32GB 内存配合 SSD 卸载的依据，但不是本机实测，速度和资源上界未证。原本公开训练记录不可照搬。Unsloth 公开 GGUF 路线要求 Transformers >=5.18、gguf >=0.17.0，须在获准时验证固定 Unsloth/Zoo 与实际 Python、Torch/CUDA、Triton、PEFT、TRL、safetensors、tiktoken、Windows wheel/内核共存。原候选公开 Python 支持 3.9–3.14，不能在 3.15.2 控制服务中硬安装。优先独立环境，具体版本待核，不随意升级其他依赖。

| 内容 | 已知预算 |
|---|---:|
| GGUF 两片 | 约 36.24 GB |
| RadixArk 11片与配套 | 约 46.92 GB |
| 两来源小计 | 83.16 GB |
| 40 个目标 BF16 逻辑载荷 | 520 MiB |
| rank=16、BF16 A/B 载荷 | 6.5625 MiB |
| rank=16、FP32 A/B 载荷 | 13.125 MiB |
| 历史保守完整预算 | 381.07 GB |
| 历史 D 卷余量 | 242.89 GB（历史快照，不保证当前） |
| 历史估算缺口 | 138.18 GB |

520MiB 是目标矩阵总量，不代表只需这么多空间或内存。改动所在 RadixArk 第6–10片公开合计 24,777,385,612 字节；具体副本与临时峰值会受到重写工具和 N0/N1 成品大小影响。原打包器扫描根部、tensors/ 的 safetensors，重复张量可能失败，不得增加同名补丁文件来冒充覆盖。

资源峰值按实际每个卷核算：
新增缺失输入 + 同时保留 N0/N1 + 独立重写分片 + 安全临时输出 + SSD 卸载/编译缓存/检查点 + 原规定安全余量。允许研究只为第6–10片建立独立副本、其余受保护只读来源复用，但必须先证明不会写穿、不会引入重复输入，不能未经核定直接抵扣预算。禁止删原件、擅自清理磁盘、借 Rel 目录作临时空间。训练、量化和实推必须错峰；ML01 负责确定独占时段，无法核资源归属时不启动。

源码及指南：[GGUF 训练 API 与硬件说明](https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/gguf-training)；[Windows 兼容说明](https://unsloth.ai/docs/get-started/install/windows-installation)；[Basalt 输入张量扫描](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/tools/convert/checkpoint_file.py#L29-L61)。

### 5.3 统一真实输入和末轮学习范围

Qwen4 原生 tokenizer 与基于兼容 Jinja 的处理可能出现同文不同 token；Unsloth 公开 GGUF 模板 11373B 与新 Qwen/RadixArk 11897B 不同，监督边界也不同。Basalt 使用 Qwen 原生分段协议；正文中的字面控制符不能被误识别为协议标记。GGUF ignore_merges 的分词行为存在静态差异风险，必须核实际结果。

检查特殊语义：248044 endoftext（padding/停止/PLE 重置分别核），248045 im_start，248046 im_end，248068 think，248069 /think（思考关闭时属于预填）。固定思考、历史处理、推理参数；原生标签可能覆盖历史助手轮，不可直接作为“仅末轮”监督。

伪码（接口示意，非已运行代码）：

~~~
P = 原生编码(messages 去掉最后助手消息, add_generation_prompt=True)
S = 原生分段编码(messages, add_generation_prompt=False)
T, L = 逐段编码 S 并由原生 trainable 边界得到 IDs 和 labels
assert T[:len(P)] == P
依已知最后助手轮次边界，而非字符串搜索，定位末轮可见正文
历史、角色头、padding、预填思考标记及非本任务内容 -> -100
仅保留末答正文及真实协议要求的唯一轮末符；结束后的换行不学习
collator 输出 input_ids, attention_mask, labels
核实际 Trainer 首个 batch 三项准确相同
~~~

第一次关闭 packing，不让 Trainer 自动再渲染、再分词或覆盖预制 labels，因果损失位移只发生一次。验收用两轮非空助手对话、用户正文含字面 <think>；第一答作为上下文但监督数量为0，第二答非空且监督边界准确，控制符不误解析。前缀不相同就定位模板、分词或 thinking 配置，不默默截断、取最长公共前缀或择优删样。公开 tokenizer 可在无权重阶段先核；真实 GGUF 重建词表、实际训练 batch 及 Basalt 入模 token 在各自阶段独立核实。

来源：[Qwen 原生分段与标签实现](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4/blob/b5e5f103d0413640b83981af5b9cb932fd0e6d53/encoding_qwen4.py)、[Basalt 同版编码器](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/serve/models/qwen4_encoding.py)、[Qwen 官方编码反例](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/README-tokenizer.md)、[Unsloth 分词重建](https://github.com/unslothai/unsloth/blob/2d37cab6f732e8c971e98616f64cfb6abe684e9c/unsloth/models/gguf_packed_archs.py#L1816-L1845)。

### 5.4 D2 最低成本先行任务

- 固定版本及来源等级，不下载权重；说明 X12 缺失证据。
- 列出第6章 40 项完整映射、依赖和权限矩阵。
- 核对已批准公开 tokenizer 元数据，冻结训练和留出虚构规则输入及监督规约（执行验证仍按授权）。
- 准备无权重低秩合成矩阵正反例、零增量/弱增量/错位判读规则及容差冻结方法。
- 核实际资源峰值计划，确定 G0/G1/N0/N1/O 的对照判据、实推预算与回退方案。
- 利用既有页面职责和接口修 D2 演练状态误提示，原 ML01 与 D0/D1 回归；具体接线从当前代码确认，不另建系统。

D2 输出：来源/身份/配置、资源预算、编码及末轮监督规约、实验设计与正反例；X12、X13 等原判据由原决策人独立裁定。不能修改同源门或把预案已写视为实际验证通过。未获准不得进入后续。

## 6. D3（V2–V3）——真实映射与无增量 N0

前置：D2 获准、真实权重及转换/推理分项获授权、资源隔离成立。先验证坐标与 N0，不先训练。

### 6.1 指定的 40 个目标

语言模型40个主层（0起），30个 GDN、10个 QSA。只训练以下 10 层：

| 层号 i（零起） | RadixArk 分片 | 投影数 |
|---:|---:|---:|
| 3 | 6 | 4 |
| 7 | 7 | 4 |
| 11 | 7 | 4 |
| 15 | 8 | 4 |
| 19 | 8 | 4 |
| 23 | 8 | 4 |
| 27 | 9 | 4 |
| 31 | 9 | 4 |
| 35 | 10 | 4 |
| 39 | 10 | 4 |
| 合计 | 5 个分片 | 40 |

HF 规范名：model.language_model.layers.{i}.self_attn.{p}.weight。训练端预计 model.layers.{i}.self_attn.{p}，解析真实模块与 PEFT 包装前缀后才能确认。不能以名称后缀模糊匹配。

| p | 逻辑形状 [out,in] | GGUF/Basalt 名称 | rank16 A 形状 | rank16 B 形状 |
|---|---|---|---|---|
| q_proj | 8192×2048 | blk.i.attn_q.weight | 16×2048 | 8192×16 |
| k_proj | 512×2048 | blk.i.attn_k.weight | 16×2048 | 512×16 |
| v_proj | 512×2048 | blk.i.attn_v.weight | 16×2048 | 512×16 |
| o_proj | 2048×4096 | blk.i.attn_output.weight | 16×4096 | 2048×16 |

rank16 每层 344064 参数，10 层 3440640，恰有80个 A/B 张量。40个目标原始参数 272629760，BF16 合计520MiB。Basalt v0.3.14 四项映射均为 MAT,id，因此 RadixArk→Basalt 不应额外交换 Q/gate 或 K/V。Q 是16头，每头512行，由前256 query 后256 gate 组成；错误理解为全部前4096是query、后4096是gate。GDN 专用重排、indexer 融合与拆分不能套在此路径。尤其 K/V 同形状，形状校验无法发现互换。

来源：[Basalt 真实映射](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/tools/convert/checkpoint_tensors.py#L51-L64)、[QSA 门控实现](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/src/models/qwen4exp/kernels/qsa.cu#L516-L524)、[Unsloth GGUF 逆映射](https://github.com/unslothai/unsloth/blob/2d37cab6f732e8c971e98616f64cfb6abe684e9c/unsloth/models/gguf_packed_archs.py#L792-L839)。

### 6.2 Unsloth→HF 的坐标验证

生成 expected = 10 层 × 4 个完整投影名；解析加载器、实际模块路径、in/out_features；要求 resolved_names == expected、40项一对一、无重复。只剥离已知 PEFT 包装前缀。不能通过试多种排列、选最接近的一种来建立坐标。

| 验证 | 合成输入（设计，未执行） | 预期 |
|---|---|---|
| 零增量 | 所有 B 为零 | 未改目标经同法转换一致 |
| 已知非零 | 不同层、行列、符号和幅度 | 目标映射与方向正确 |
| 错位负例 | 互换 K/V、Q/gate、换一层/转置 | 检验必拒 |
| 弱增量 | BF16/量化间隔附近，一部分改行最大值 | 损失符合独立预计算，不必每项都改变 |

优先覆盖 Q 行255/256/511/512、末头界线，K/V 相同尺寸不同符号，O 输入输出交换，3/19/39 层不同分片；容差在看到候选前固定，基于精度及零增量基线。合成正反例先证明工具抓得到错法；真实模块获准后在相同输入向量 x 下核适配器开关差等于 s·B(Ax)，并确认训练侧与目标位置含义对应。这是实际坐标与数值兼容证据，不能倒推历史同源。

### 6.3 N0 真实构建

使用原样只读 RadixArk；若原方案已经冻结具体精度和转换命令，沿用。未冻结时以下为固定源码支持的候选双臂构建方式，先独立核定，未在本机运行：

~~~
python tools/convert/convert.py --checkpoint <只读RadixArk目录> --out <隔离N0.basalt> --name ML02 --dense-i8 only --dense-i8-scale fp32 --ple-q iq4_nl --workers 1
~~~

--dense-i8 only 使目标仅用 INT8 行编码；该版本加载器优先 dense_i8，跳过同名 GGUF 投影。只改 GGUF 影子可能根本不进入实际推理。默认 checkpoint 对符合分块条件的投影使用 Q6_K，其他 Q8_0；不是公开官方包布局。若原规则锁默认，就两臂都使用相同 Q6_K/Q8_0 并核其实际分区。FP16 行 scale 的转换和读取长度源码存在风险，首轮候选明确 FP32。保留现有 NVFP4 专家及尺度，不强制再次校准或自动调用只适合高精度专家的选项。原转换 --verify --checkpoint 分支可能为 Mistral5 专用，不能作为 Qwen4 完整验证。内置来源指纹首尾64MiB及大小不足以证明中间目标改变，另核完整文件和实际推理张量。

来源：[转换选择分区](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/tools/convert/convert_sources.py#L62-L105)、[CLI 参数](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/tools/convert/convert.py)、[引擎选择真实投影](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/src/models/qwen4exp/load/engine_run.cpp#L151-L176)、[INT8 绑定](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/src/models/qwen4exp/load/dense_i8.cpp#L25-L51)。

D3 通过：40/40 实际坐标、能区分错误的正反例、N0 同版实载且获准最小推理完成，实际 prefill 和 decode 的投影路径可核。失败：任何坐标不明、N0 不可用、零增量导致未预期变化、资源或输入不合规，停在最早失败位置，不先训练、不重试刷通过，保持所有原件与 O 完整。

## 7. D4（V4–V5）——最小技术训练与真实恢复

前置：D3 通过且获准最小训练；冻结虚构技术规则及独立留出样本，绝不读17册原作、私人聊天或金标、使用未批准数据。

步骤：

1. 使用固定 Unsloth 训练环境的 Python API，FastLanguageModel.from_pretrained 配 gguf_file 指向固定第一片、gguf_packed=True、offload_layers="auto"。第二片同修订，加载参数须依固定接口核定；不反量化完整35B，不把公开 notebook 直接粘贴。公开示例会训练其他 GDN 模块，与本项目不同。
2. get_peft_model 接 40 个完整模块白名单，普通 LoRA，bias="none"，不启用 DoRA、rsLoRA、不允许额外可训练模块。rank/alpha/学习率/步数/上下文/梯度累积/种子/恢复预算事先冻结；候选 r=16、alpha=16，是否采用由原规约决定。只训练指定QSA，不训练专家、PLE、GDN、indexer、MTP、共享专家、超连接、embedding、lm_head、视觉或底座。
3. 注入后核 requires_grad 完整集合，若 r=16 则恰有80个 A/B、3440640个参数。仅总数吻合不足以证明范围正确。
4. 首个已批准训练步核 batch、loss 有限、梯度未越界、适配器出现有效更新、设备和磁盘在原预算内。普通 LoRA 初始化可能部分 A/B 首步梯度为0，不以每个参数首步非零作为门槛。通过才完成获准小批次；不自动追加步数或训练数据。
5. model.save_pretrained 保存原精度 adapter_model.safetensors 与 adapter_config.json 等实际所需元数据，核 A/B 名称、形状、dtype、缩放及底座身份。不使用默认导出 Q8 GGUF adapter 作迁移母本，不只留 merged GGUF。
6. 从磁盘重新加载适配器比较保存前后结果，G0 不挂载、G1 挂载，保持同输入与设置。独立留出效果必须超过重复运行自身波动并符合原技术判据。loss 降低不等于学会，更不等于人格提升。
7. 原 ML01 断点恢复机制负责任务；若 V5 要验证续训，实际恢复 optimizer、scheduler、随机状态、数据游标、有效步数及适配器，证明从完整检查点继续、无重复/漏步。仅重载 adapter 推理不等同续训。区分观察进度和已持久化检查点。

产物：版本化适配器、原始训练配置、真实首个 batch 的非敏感判据记录、参数集合、保存/恢复结果、G1−G0 对照、实际资源峰值。首步异常、越白名单、恢复不一致、留出无区分力时按 ML01 保存退出或正常释放，不迁移，不改题择优重跑。

来源：[Unsloth 固定加载器](https://github.com/unslothai/unsloth/blob/2d37cab6f732e8c971e98616f64cfb6abe684e9c/unsloth/models/loader.py)、[GGUF 训练与保存](https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/gguf-training)、[PEFT 适配器格式](https://huggingface.co/docs/peft/en/developer_guides/checkpoint)。

## 8. D5（V6–V7）——精确合并、同法重打包、实推及原包恢复

### 8.1 按实际验证坐标合并，只修改副本

RadixArk 40 项 attention 保留 BF16；专家 NVFP4、PLE FP8。无需解量化专家或高精度导出完整模型。Unsloth 的通用 ModelOpt NVFP4 合并保存路径明确拒绝直接整模合并，不能绕过该保护；只用已批准的逐张量 BF16 目标合入，保留原始全部其他内容。

公式：标准 LoRA 增量 ΔW = (alpha/r) × FP32(B) × FP32(A)；W1 = BF16_RNE(FP32(W0) + ΔW)。

~~~
for name in verified_40_canonical_names:
    A[r,in], B[out,r], alpha, r = 从原精度适配器及配置读取
    W0 = 从真实索引定位 RadixArk 原 BF16 张量
    require 白名单/形状/dtype/坐标/源分片/配置都已核定
    s = alpha/r   # 普通LoRA；特殊缩放、转置或额外模块不照搬
    for output_row_block h:
        delta = s * fp32(B[h,:]) @ fp32(A)
        if D3证明相同坐标: 直接使用
        elif 已经证明基变换: 严格使用 P_out * delta * P_in^T
        else: 停止，不猜
        W1[h] = BF16_RNE(fp32(W0[h]) + delta)
        独立重读副本、核对参考结果
~~~

仅在最后舍入一次，不要 A@B、额外转置、二次缩放或临时放大 alpha。先用已验证 Δy=s·B(Ax) 核方向；弱增量可能被舍入抹掉，必须如实报。只写独立新副本，重写目标所在真实分片和必要索引；根目录和 tensors/ 每个有效张量须唯一。禁止写穿硬链接、覆盖原始 RadixArk 或原包。全部非目标权重、专家码与尺度、PLE、MTP、视觉、GDN、索引器、路由器、共享专家、超连接、embedding、输出头、tokenizer 等保持不变。核未改张量而非仅文件大小。失败副本不覆盖成功产物。

来源：[Unsloth 明确拒绝 ModelOpt 整模合并](https://github.com/unslothai/unsloth/blob/2d37cab6f732e8c971e98616f64cfb6abe684e9c/unsloth/models/modelopt_nvfp4.py#L579-L604)、[PEFT LoRA 缩放定义](https://huggingface.co/docs/peft/main/en/package_reference/lora)、[Basalt 专家处理](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/tools/convert/checkpoint_experts.py#L340-L365)。

### 8.2 使用 D3 同一命令构建 N1

只将 --checkpoint 指向独立合并副本，--out 指向新的 N1；工具版本、精度、构建参数、实际环境与 N0 相同。保留 N0/O，不将原 O 的专家偷换入候选。

INT8 行编码若采用候选方案：s_i = max(|W_i|)/127；q_ij = clip(roundEven(W_ij/s_i),-127,127)（零行依真实转换器规则）；实际权重为 q_ij × s_i。核码与 FP32 scale 同时读取；修改行最大值会让整行尺度变化，因此其他列也可能出现合理解码差异。Q6_K 路径则用真实分块解码，不能套 INT8 行公式。

| 差异 | 具体计算 | 说明 |
|---|---|---|
| 理想增量 | ΔW = s·BA | 训练适配器原始信息 |
| BF16 实增量 | FP32(W1)−FP32(W0) | 确定 BF16 舍入消失的部分 |
| 打包实增量 | decode(N1)−decode(N0) | 核最终使用分区、码及尺度 |
| 真实运行差 | f_N1(x)−f_N0(x) | 确定实际推理有无可区分变化 |

零增量同法打包应有一致推理张量；实际增量须与独立按规则计算的参考结果吻合。每项报告非零覆盖率、范数、方向、误差及消失层；只要求符合事先规则，不要求所有元素均变化。对照实际运行读取的名称、区段及数据，覆盖 prefill/decode；不得只报包哈希不同、公开格式说明、文件大小或“输出像学过”。若增量在 BF16 或最终量化消失，明确停点，不擅自放大增量或更换精度。

来源：[行量化实现](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/tools/convert/checkpoint_tensors.py#L328-L350)、[实际预填投影](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/src/models/qwen4exp/prefill/qsa.cpp#L30-L68)、[实际解码投影](https://github.com/FahadAlAlawi/Basalt-RTX40/blob/b64b811f750f4ad9aba65f0fd48725cdb9dc789b/src/models/qwen4exp/decode/layer_run.cpp#L136-L253)。

### 8.3 实际对照与归因

仅用 D2 冻结且与训练不重叠的虚构技术留出对话。相同 tokens、历史、上下文、思考、生成、种子、草稿设置，与真实发送版本严格绑定；模型逐个加载，既看首答也看连续追问，区分原答、程序处理、最终可见输出。原 Basalt 包仅作为外部 O 对照和回退目标。若原规则允许控制实验关闭草稿，v0.3.14 支持 --spec 0，但必须所有相应臂一致，不能现场调优。

| G1−G0 | N1−N0 | 判断 |
|---|---|---|
| 有可靠改善 | 同方向改善，保护项未退化 | 有迁移/部署效果证据，申请 D6，不自动上线 |
| 有可靠改善 | 无改善或反向 | 迁移未通过；回查 BF16、最终量化、坐标、编码和实读 |
| 无可靠改善 | 无可靠改善 | 尚未证明本轮训练有效，不直接归罪 Basalt |
| 无可靠改善 | 表面改善 | 不能归因 LoRA；核波动、底座和评价，不择优重试 |

原判据的学习分、迁移比例、保留项、预算和重复设计在看到结果前冻结，不改变题目或阈值。技术试验只验证学会新规则，未来 ML07–ML09 人格质量另有评估（独立判断、价值冲突、记忆归属、情绪表达、纠错及长对话，不等于本阶段通过）。

### 8.4 V7 回退、异常处理

保存有效检查点，核自己的执行器和资源归属，按 ML01 原机制正常退出候选，释放 GPU、文件锁与工作进程，恢复原先绑定的 O 与配置。不能确认释放时保持待核，不抢占、强关、停他人服务或重复启动；不因候选失败覆盖稳定版本。记录“候选技术验证失败”和“原包恢复成功”两个独立结果，不能自动升级阶段。

D5 通过：40项真实增量分层证据、N1 实际加载与应有推理张量绑定、G1−G0 与 N1−N0 原规则达标、保护项与真实恢复通过。否则明确最早失败与未验证项。

## 9. D6 本人操作和正式技术验收

利用已验收 ML01：本人查看 UI18/19 及实际版本 → 选择候选 → 按批准的独立新对话验证 → 观察真实结果 → 正常结束候选 → 切回原模型 → 核原模型还可使用。D6 不等于许可 Rel 业务上线，三个体验页按原授权独立开放。研发替本人操作成功不算本人验收。

| 项目 | 通过证据 | 当前状态 |
|---|---|---|
| 固定路线公开实现依据 | 原作者文档和固定源码 | 设计有依据 |
| X12 首次同源 | 真实来源与输出绑定；原决策人独审 | 未证 |
| X13 编码及监督 | 实际 token/末答标签与实际 batch 一致 | 未实测 |
| 40 项映射及 N0 实推 | 实际坐标、故意错位拒绝及真实加载 | 未执行 |
| 最小训练和适配器保存 | 白名单、梯度、G0/G1、原精度适配器 | 未执行 |
| 完整断点续训 | 原检查点恢复 optimizer/scheduler/随机/数据游标 | 未执行 |
| BF16 合入与最终打包 | 目标数值、量化码/scale、非目标保护、实际读取 | 未执行 |
| N1−N0 | 独立新对话，原判据有改善且无不可接受退化 | 未执行 |
| 安全回退 | 正常退出、GPU/锁证据、O 实际恢复 | 未执行 |
| 本人操作 | 本人通过原机制验收 | 未执行 |

## 10. 最小工程增量与交付物

沿用现有接口、任务执行器及测试；先核实际调用链而不是猜文件路径。ML02 的身份/预案/映射、技术样本编码、训练/适配器、目标副本合入及转换、独立评测作为既有业务职责实现。只能在明确必要时增加对应的最小业务实现，不新建调度、签封框架、管理工具、通用包装或重复页面。修改前基线、隔离分支/目录、回退包按原工程规范保存；凡方案更换遵守分支与封存规则，不把单次实验混入正式路径。

通过既有任务账本及产物位置保留以下可核结果（不是规定新建专门文件）：

- 固定输入版本、完整摘要及实际工具身份；来源三档证据与 X12 裁决。
- D2 token/标签、配置与样本版本、学习及迁移指标的冻结证据。
- 40 项清单、实际名称/shape/dtype/源分片/坐标、正反例、零增量结果。
- N0 完成与独立加载；D4 首步和资源峰值、原精度适配器、恢复证据。
- 每项 BF16 和最终包解码对比、实际加载区段及推理对照。
- 原问、原答、实际显示/评分的区别；不向未经批准的模型或外部服务传真实私人材料。
- 失败原因、原件保留、资源释放、回退与本人审签。

## 11. 给 ML02 开发 Codex 的直接接续指令

> 从现有 D2 检查点接续。保留固定双模型，不研究单模型替代、不改原方案版本、不加载权重。先复用现有 ML01 与19页，完成六项无权重准备：固定修订及真实环境计划、标清 X12 来源证据档、完整40项映射、冻结末轮 token/标签规约、能判别错位的合成反例设计与验证（在原授权内）、计算实际资源峰值与独立配对验收条件。纠正 D2 隔离演练错误提示。提供最小差异及待审条件。
>
> X12 未过不得自动缩小标准。D2 未获放行不得下载权重、实际转换或启动模型。D3 得到独立授权以后先做真实映射及 N0，不先训练。D4 只做批准的最小合成规则试训及真实恢复。D5 用同一参数构建 N1，做数值/实读与 G1−G0、N1−N0 留出对照，再执行原包恢复。D6 由本人验收。失败留证，从最早能够证伪假设的环节定位，不重跑刷分、扩大预算、改题或新增管理系统。
>
> 保护 Rel 第六阶段及正式运行环境，严禁未经授权的模型调用、私有库访问、原作读取、上传数据和服务控制。依原授权边界自主推进；真实阻断、关键里程碑和必要裁决直接汇报总控。

## 12. 结论与当前授权边界

双模型完整技术路线已形成具体可实施规格，尚无证明其一定不可行的硬阻断，也没有本机成功证据。D2 的无权重准备具有实施条件，但历史同源证据依旧缺失。若无法直接取得相同输入绑定，兼容性只能作为另获批准的独立实验结论，不能替代或冒充历史同源。必须在 D3–D5 的真实受控阶段验证坐标、编码、训练、恢复、量化和实际回答，之后才进入 D6。

本次交付只整理公开研究与开发规格，没有下载权重（包括片段）、加载模型、GPU 推理、训练、合并、转换、重新量化、启动服务、读取私库、改变原方案、修改任何业务项目代码，亦未向开发 Codex 派工。下一阶段由原总控按现行规则审定。
