# 第三方组件声明 · Third-Party Notices

本项目内联分发以下第三方组件，按各自许可证要求在此保留版权与许可声明。

## three.js r128

- 项目：three.js
- 版本：r128（`REVISION = "128"`）
- 来源：https://threejs.org · https://github.com/mrdoob/three.js
- 许可证：MIT
- 文件：`kit/vendor/package/build/three.min.js`、`kit/vendor/package/examples/js/controls/OrbitControls.js`
- 分发方式：
  - 生成结果 `dist/*.html` 与 `out/*.html` 会把 `three.min.js` 内联进 `<script>`
  - Python wheel（`scene-kit`）会把这些文件打进包内

```
The MIT License

Copyright © 2010-2021 Three.js Authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## 其他

- 蓝图与 GLB 生成只依赖 Python 标准库 + Pillow（BSD-like，**不做内联分发**，由用户自行安装）+ numpy（BSD，同上）。
- 仓库里的字体使用系统字体（Windows `Microsoft YaHei` 等），不随包分发字体文件。
