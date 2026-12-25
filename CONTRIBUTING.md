# Contributors & Contributing（贡献者与贡献指南）

## Contributors & Upstream Credits（贡献者与原作者致谢）

- **[@KaiserBelial-gyb](https://github.com/KaiserBelial-gyb)** — Project creator & maintainer of `academic-paper-typesetting` (offline Paper Template integration, publication-grade vector Matplotlib kit, XeLaTeX build/audit workflow, cover/division-page PDF tooling, and native `.docx` export engine).
- **[Jie Ding (`JieGroup`)](https://github.com/JieGroup) / [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer)** *(MIT License)* — Original author and upstream reference for our optional user-selectable **`academic-polishing`** sub-module ([references/academic-polishing-module.md](references/academic-polishing-module.md) & [examples/polishing-before-after.md](examples/polishing-before-after.md)). We gratefully acknowledge the original six-layer academic humanization framework, claim-evidence discipline, and funding-proposal register, and retain full MIT license attribution.
- Upstream works credited by `academic-humanizer`:
  - **[blader/humanizer](https://github.com/blader/humanizer)** *(MIT License)* — General AI-writing pattern catalog.
  - **[koaeraser/ARMS](https://github.com/koaeraser/ARMS)** — Claim-evidence and numerical-precision standards.

---

## How to Contribute（如何参与贡献）

欢迎通过 GitHub Issue / Pull Request 或加入交流 QQ 群 **`306324521`** 参与共建：

1. **保持全平台通用性**：新增模块或脚本请遵循通用 Agent Skill 规范，避免绑定单一 AI 客户端或硬编码本机路径。
2. **模块化命名规范**：新增可选子模块请在 `references/` 下按 `<module-name>-module.md` 命名，并在 `SKILL.md` 的 *Optional User-Selectable Sub-Modules* 中注册。
3. **尊重开源协议**：如参考或整合了第三方开源项目，请在对应模块头部、`CONTRIBUTING.md`、`README.md` 与 `LICENSE` 中明确注明原作者与许可证。
