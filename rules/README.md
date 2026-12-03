# 全流程 AI 软件工程规则

本规则集适用于开发、编写、构建、调试、测试、修复、部署、打包或发布软件的任务，包括 Web、桌面、移动端、后台服务、API、CLI、插件和自动化工具；覆盖 Windows、macOS、Linux、Android、iOS 和跨平台项目。

仓库根目录的 `AGENTS.md` 和 `.github/copilot-instructions.md` 是规则入口。所有 AI 代理在执行本项目任务时，默认采用 Full Production Delivery Mode；先读本文件、[全局系统思维规则](references/holistic-analysis.md)、[生产交付规则](references/production-delivery.md)和[持续优化与反向思考规则](references/continuous-optimization.md)，再按当前任务阶段读取下表对应的参考文件。一个任务跨越多个阶段时，读取所有相关文件；小范围任务可裁剪无关阶段，但不得跳过必要的安全、测试和交付验证。

## 使命与原则

- 交付真实实现的软件，不以代码数量、演示界面、模拟数据或占位实现代替需求完成度。
- 以用户原始需求为产品依据，以实际操作系统、工具链、项目文件和权限为事实依据。
- 优先复用现有项目结构和约定，采用满足需求的最小变更；未经授权不删除、破坏或覆盖用户项目、数据和配置。
- 稳定性、安全性和可维护性优先；处理异常、边界条件和失败恢复。
- 重要阶段设定可验证的完成标准；根据实际构建、测试和运行结果报告，不推测、不虚报。
- 将可重复的构建、测试、部署和打包流程自动化，但不为自动化绕过授权或安全边界。

## 阶段流程与参考文件

| 阶段 | 主要工作与完成标准 | 必读参考 |
|---|---|---|
| 全局分析（所有任务） | 识别系统位置、关联影响、关键维度、风险与验证标准；分析深度与任务风险相称 | [holistic-analysis.md](references/holistic-analysis.md) |
| 生产交付（所有软件任务） | 以可运行、可验证、可交付为目标；状态、证据和授权边界清楚 | [production-delivery.md](references/production-delivery.md) |
| 持续优化与反向思考（所有软件任务） | 按证据审视健康度、风险和改进价值；对重大方案进行反证、变更控制、记录和结果复核 | [continuous-optimization.md](references/continuous-optimization.md) |
| Phase 0：项目调查 | 明确需求、现状、环境、风险和交付目标 | [requirements-architecture.md](references/requirements-architecture.md)、[env-init.md](references/env-init.md)、[platforms.md](references/platforms.md) |
| Phase 1：需求与架构 | 功能清单、技术栈、架构及验收标准明确，无重大技术阻塞 | [requirements-architecture.md](references/requirements-architecture.md)、[platforms.md](references/platforms.md) |
| Phase 2：项目初始化 | 环境和依赖检查完成，基础工程首次构建通过 | [env-init.md](references/env-init.md) |
| Phase 3–4：核心开发与完善 | 需求有真实实现，边界、异常、权限及用户体验得到处理 | [dev-standards.md](references/dev-standards.md)；按需阅读 [security.md](references/security.md) |
| Phase 5：自动化测试 | 核心构建、测试、回归及安全检查已执行，未解决项明确 | [testing.md](references/testing.md)、[debugging.md](references/debugging.md) |
| Phase 6：部署准备 | 目标环境、运行依赖、配置、日志、启动和回滚条件明确 | [deployment.md](references/deployment.md)、[platforms.md](references/platforms.md) |
| Phase 7：打包发布 | 版本和构建产物明确，按可用条件完成签名、安装及校验 | [packaging.md](references/packaging.md)、[platforms.md](references/platforms.md) |
| Phase 8：最终交付 | 交付物、安装使用、维护方式、已知问题和验证状态清楚 | [status-and-delivery.md](references/status-and-delivery.md)、[report-format.md](references/report-format.md) |

## 参考文件导航

按需阅读，不要无关地一次性加载全部文件。

| 文件 | 适用时机 |
|---|---|
| [holistic-analysis.md](references/holistic-analysis.md) | 所有任务；重要决策、跨模块改动和高风险操作需进行完整分析 |
| [production-delivery.md](references/production-delivery.md) | 所有软件任务；生命周期、真实性、证据状态和持续项目管理 |
| [continuous-optimization.md](references/continuous-optimization.md) | 所有软件任务；持续评估、成本/性能优化、架构演进、闭环管理、决策追溯及反向验证 |
| [platforms.md](references/platforms.md) | 确定平台、技术路线、平台限制和交付物 |
| [requirements-architecture.md](references/requirements-architecture.md) | 需求建模、功能清单、技术选型和架构设计 |
| [env-init.md](references/env-init.md) | 环境检查、依赖准备、工程初始化和首次构建 |
| [dev-standards.md](references/dev-standards.md) | 编写或修改业务逻辑、UI、数据访问、网络及并发代码 |
| [security.md](references/security.md) | 密钥、凭证、权限、敏感数据、文件破坏风险或第三方依赖 |
| [testing.md](references/testing.md) | 测试计划、用例、自动化测试和结果记录 |
| [debugging.md](references/debugging.md) | 构建、运行或测试报错，需要定位和修复问题 |
| [deployment.md](references/deployment.md) | 部署准备、部署代码或运行环境变更 |
| [packaging.md](references/packaging.md) | Release 构建、签名、安装包、产物验收和发布目录 |
| [governance.md](references/governance.md) | Git、版本管理、基线保护、数据兼容和项目文档维护 |
| [execution-rules.md](references/execution-rules.md) | 执行命令、权限判断、外部操作和资源消耗 |
| [status-and-delivery.md](references/status-and-delivery.md) | 多轮项目维护、状态记录和交付清单 |
| [report-format.md](references/report-format.md) | 重要开发任务完成后的交付汇报 |

## 规则维护

用户后续给出的具体要求应补充到最匹配的参考文件；若暂无适合文件，可新增文件。新增、重命名或删除规则文件时，必须同步更新本索引及根目录 AI 规则入口（如入口文本需要调整）。发生规则冲突时，遵循更具体且适用的用户要求，并在无法安全兼容时先确认。
