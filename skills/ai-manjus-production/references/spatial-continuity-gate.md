# 导演空间与场面调度合同

默认空间规划只使用两种生产资产：

1. `SPATIAL-CONTRACT-*`：直接写给模型的可观察文字合同。
2. `FF-* / TAIL-*`：真正提交给图片或视频模型的画面锚点。

`BLOCKING-PLAN/GEO` 属于可选导演研究材料，不是默认生产资产：不要求生成、不上传 provider、不作为放行条件。俯视图包含强烈透视先验，即使 prompt 写“不要继承俯视角度”，图片模型仍可能生成高机位。只有 provider 明确支持且已实测 depth / pose / layout 控制 socket 时，才能另开实验路线；普通 Nano Banana 与 H3 参考图路径禁止上传 floor plan/GEO。

此做法参考正规影视 blocking：导演逐时刻决定演员和摄影机位置；floor plan 记录摄影机、演员和关键道具；对话场通常让机位留在动作轴线同侧，以维持屏幕方向。参考：[StudioBinder blocking](https://www.studiobinder.com/storyboard-blocking/)、[StudioBinder shot-list floor plan](https://www.studiobinder.com/templates/shot-list/video-shot-list-template/)、[Adobe 180-degree rule](https://www.adobe.com/nz/creativecloud/video/discover/what-is-the-180-degree-rule.html)、[Filmmakers Academy blocking](https://www.filmmakersacademy.com/glossary/blocking/)。

## 1. 可选 BLOCKING-PLAN：非默认研究材料

仅在复杂空间无法用文字合同澄清、且导演主动需要时才创建；不得进入普通生成请求。尾帧续拍不需要重建。

若创建，至少画出：

- 房间轮廓、门窗、墙面、不可移动家具和功能区；写实际尺寸或可信比例。
- 角色起点/终点、身体朝向楔形、视线目标、手持物、当前动作阶段；多人分别用稳定颜色和 ID。
- 关键道具位置、所有者、可达路径，以及门/车/柜等边界的开合状态。
- 动作轴线 `axis_of_action`、允许摄影半圆、任何计划越轴点与越轴动机。
- 每个 setup 的摄影机 ID、平面坐标、朝向、镜头高度、焦段、景别、视野锥、近/远遮挡、背景锚点和摄影职责。
- 人物路径与摄影机路径分层绘制，标记 beat 顺序；静态 setup 明确写 `camera_path: none`。
- 光源方向、屏幕运动方向和进出边界。

好的图是可量测的生产蓝图，不是彩色圆点示意。它允许另一位导演回答：摄影机站哪里、为何站这里、能看到谁、谁遮挡谁、人物下一步走到哪里、是否越轴、关键道具当前属于谁。

## 2. SPATIAL-CONTRACT：默认空间真值

由结构化分镜直接编写并审核；若项目已有可靠 blocking JSON，也可用 `scripts/compile_spatial_contract.py` 辅助编译。图片模型只接文字合同与资产库中的原子角色/场景/道具参考。

文字合同至少包含：

- `camera`: 真实方位、离地高度、与主体距离、焦段意图、水平/俯仰、允许/禁止运动。
- `frame`: 前/中/后景，谁在画面左/右/中，遮挡上限，必须可见的空间锚点。
- `actors`: 真实 zone、身体朝向、视线、业务动作、手部占用、与桌/门/对手的关系。
- `props`: 当前所有者、位置、尺度、状态；禁止提前发生的未来状态。
- `axis`: 动作轴线、机位所在侧、角色应保持的屏幕方向。
- `end_state`: 仅视频合同使用；图片首帧合同必须省略未来路径与终点。

使用可观察关系，不写只有内部系统懂的 zone 名。例如写“摄影机位于验货桌南侧、离地 1.45 米；唐启在桌东内侧，画面右侧，朝左看韩岚；韩岚在桌西客位，画面左侧，朝右验瓶；陆沉在二人之间偏后的南门区”，不要只写 `TQ=east, HL=west, LC=south`。

## 3. Provider 输入路由

- 普通图片参考模型：角色原子图 + 单机位场景母资产 + 当前道具原子图 + `SPATIAL-CONTRACT` 文本。不得上传 `BLOCKING-PLAN/GEO`。
- H3 硬首帧 I2VA：只用已 QC 的 `FF-*` 或上一段真实 `TAIL-*`。blocking 和 handoff 编译进文字 prompt。
- 支持 ControlNet / depth / pose / trajectory 的工作流：允许上传专门渲染的控制图，但必须标明控制类型；不能把导演注释图伪装成普通参考图。
- 同一长动作续拍：父段成功后抽真实尾帧、记录时间码和 SHA256，再解锁子段。重新生成的相似首帧不得替代真实尾帧。

## 4. 生成前验证

默认硬门直接核对资产库、文字合同、请求回执与成图；若使用可选 blocking 工具，再运行 `scripts/validate_spatial_package.py`。硬门包括：

1. 文字合同的场景、setup、在场角色、关键道具与镜头合同一致。
2. 机位有高度、方向、景别、允许运动、画面层次和摄影职责；不强求虚构精确坐标。
3. 每个在场角色都有 zone、身体朝向、视线、手持物和业务动作。
4. provider receipt 中不得出现 `BLOCKING-PLAN/GEO` 图片；实验控制路由必须与正式生产分离。
5. 首帧合同不得泄漏未来动作、结束位置或完成后的支付/交接状态。
6. 多人交易首个建立镜头必须仅凭功能区、货权动作和入口关系看懂谁拥有场所、谁卖、谁买、谁闯入。
7. 同一地点多机位由批准的空场 `LOC-MASTER` 派生，固定地板、门窗、桌柜、货架、收银台和灯具不变。
8. 每个叙事关键道具必须登记独立 `ATOM-PROP-*` 单物件、单角度、单状态参考图；不得只靠文字描述，也不得从角色板或场景板中猜。它必须在首次被角色发现、拿取或交易之前的父镜首帧/尾帧中已经可见，并绑定 `prop_id, reference_sha256, owner, position, scale, state`。下一段若要求一个此前不可见的关键道具突然出现，拒绝提交并退回 Assets/Storyboard。

## 5. 成图与成片反向核对

`FF-SPATIAL-QC` 必须观察成图，而非复述 prompt：逐角色记录 `observed_zone, body_orientation, eyeline_target, hand_occupancy, role_evidence`，并记录 `camera_height, camera_axis_side, horizon_level, background_anchors, duplicate_actor_count, future_action_already_completed, prop_scale_plausible`。

出现以下任一项即拒收：

- 高/低机位与合同不符、越轴、屏幕方向反转、人物无过程换位。
- 同场角色消失、重复人物、海报式并排看镜头、关键遮挡超过合同。
- 道具所有权、尺度或状态错误；支付、开票、交接等未来动作已提前完成。
- 固定场景元素改变，或画面出现分屏、文字、片场设备。

输出 `E##_空间连续性表.csv`、逐 setup 的 `SPATIAL-CONTRACT-*.json/.txt` 和逐首帧 `FF-SPATIAL-QC-*.json`。`E##_blocking-plan.json` 仅在可选研究路线存在。证明不足时不得生成。
