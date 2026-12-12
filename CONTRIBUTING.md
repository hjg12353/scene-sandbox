# 贡献指南

感谢你愿意参与。这个项目的目标很窄：**一份 JSON → 蓝图 + 可双击的沙盘 + GLB**，不装服务、不联网。

## 先跑起来

```bash
python -m pip install pillow numpy
python kit/doctor.py        # 环境自检
python tests/run.py         # 11 项回归，必须全绿
python kit/selftest.py      # 套件全流程
```

## 仓库分三层

| 目录 | 角色 | 改这里的影响 |
|---|---|---|
| `kit/` | 通用引擎（场景 → 蓝图 / 查看器 / GLB） | 影响所有使用者，改动要配测试 |
| `tools/` + `buildings/` | 案例（商城 / 体育中心 / 公园） | 只影响示例，可自由改 |
| `skills/scene-sandbox/` | Agent skill（自带一份 kit） | 改完必须 `python skills/scene-sandbox/sync_kit.py` 同步 |

## 提 PR 前

1. `python tests/run.py` 全绿
2. 产物可复现：重跑 `tools/gen_*.py` 后 `git diff -- dist buildings` 必须为空
3. `python skills/scene-sandbox/sync_kit.py --check` 一致（改了 kit 时）
4. **不新增第三方依赖**（Pillow、numpy 之外）；确需引入，先在 Issue 里说明
5. 新增建筑优先写成 `buildings/*.json`，**不要改 `.py`**

## 代码风格

- Python 3.9，标准库优先，类型标注可省
- 中文注释/文档为主，标识符用英文
- 文件结尾保留换行，换行符 LF（`.editorconfig` / `.gitattributes` 已约束）
- 不提交 `out/`、`__pycache__`、本机路径、个人邮箱

## 贡献许可

提交 PR 即表示你同意该贡献以 MIT 许可纳入本项目（与项目现有许可一致）。
If you don't agree, please open an issue instead of a PR.

## 提交信息

`<类型>: <一句话>`，类型用 `feat / fix / docs / test / chore`。

## 行为准则

参与即表示同意 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。
