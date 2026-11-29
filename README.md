# 聪选 AI · 抖音短视频下载 & 文案提取 Skill

输入公开抖音作品链接或完整分享文案，获得原作品链接、发布文案、口播转写及限时 MP4 下载链接。支持免费下载 Skill、免费查询聪选积分，成功转写每次扣 1 积分。

1. 下载仓库，将 `skills/congxuan-douyin` 目录安装到客户端的 Skills 目录。
2. 在 [聪选 AI 授权码设置](https://icloverai.cn/app/skill-keys) 生成授权码。
3. 在 Skill 目录运行 `python3 scripts/jiezhi.py login`，按提示输入授权码。Windows 可用 `py -3`。之后在客户端发送抖音分享链接即可。

客户端需要能读取 Agent Skills、执行 Python 和访问聪选 API。支持自定义凭证的客户端可配置环境变量 `CONGXUAN_SKILL_CODE`。授权码可在聪选设置页撤销。

本地联调可以通过 `python3 scripts/jiezhi.py --api-base http://127.0.0.1:8108/api/v1 login` 指向本机服务。线上使用需要聪选主站提供授权码和转写接口。

[MIT License](LICENSE)
