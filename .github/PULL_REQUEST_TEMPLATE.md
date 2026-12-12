## 这个 PR 做了什么

## 检查清单

- [ ] `python tests/run.py` 全绿
- [ ] 重跑 `tools/gen_*.py` 后 `git diff -- dist buildings` 为空
- [ ] 改了 `kit/` 时已 `python skills/scene-sandbox/sync_kit.py` 并 `--check` 一致
- [ ] 没有新增第三方依赖（Pillow / numpy 之外）
- [ ] 没有提交 `out/`、`__pycache__`、本机路径或个人信息
