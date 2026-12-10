# skills/

Agent skill：把"场景描述 → 蓝图 / 查看器 / GLB"的流程固化成可复用的指令包。

```
scene-sandbox/
├── SKILL.md          # 入口：何时用、五步流程、上下文纪律、验收清单
├── references/       # 按需读：spec（格式）、commands（命令速查）
├── recipes/          # 按需读：新建场景 / 红线导入 / 加建筑 / 调布局 / 调性能 / 排错
├── kit/              # 自带的套件代码（与仓库根目录 kit/ 同步）
├── vendor/           # three.js（查看器内联用）
├── examples/         # 最小示例 / 多层示例 / 红线示例
└── sync_kit.py       # 把仓库的 kit 同步进来；--check 检查是否一致
```

## 自包含

skill 目录拷到任何地方都能独立跑（不依赖原仓库）：

```bash
python kit/selftest.py     # 7 步全流程自检
```

已验证：复制到临时目录后自检通过。

## 怎么用

- **DSH / Claude Code 这类 Agent**：把 `scene-sandbox/` 放进 skills 目录，或让 Agent 先读 `SKILL.md`
- **其他能跑代码的 Agent**：把整个目录给它，让它按 `SKILL.md` 执行
- **纯聊天模型**：只能产出 `scene.json` 和文字方案，出不了 PNG/HTML/GLB

## 维护

改完仓库根目录的 `kit/` 后：

```bash
python skills/scene-sandbox/sync_kit.py          # 同步
python skills/scene-sandbox/sync_kit.py --check  # 检查是否漂移
```

## 分发说明

skill 里的代码是**明文**的。所谓"不开源"只能靠：

1. 不公开发布仓库
2. 在许可证里约束使用范围（内部使用 / 禁止再分发）

拿到 skill 包的人可以读到 `kit/` 的源码。如果要连代码都不给，只能给成品文件（PNG/HTML/GLB），或做成在线服务。
