# Weary Bird's Algorithm Notes

个人学习笔记站：CSAPP、C++、CS61A 的读书笔记与实验记录。

- 线上地址：<https://juanniaoxx.github.io/Algorithm-notes/>
- 技术栈：MkDocs + Material for MkDocs + 自定义亮色主题

## 本地开发

```bash
pip install -r requirements.txt
mkdocs serve                          # 本地预览 http://127.0.0.1:8000
mkdocs build --strict                 # 构建（有警告即失败）
python3 scripts/check_links.py site   # 检查构建产物里的死链
```

## 目录

| 路径 | 说明 |
|------|------|
| `mkdocs.yml` | 站点配置（主题 / 导航 / 扩展） |
| `docs/` | 全部笔记内容 |
| `docs/theme/` | 自定义主题（CSS 模块 + JS 模块） |
| `theme-overrides/` | Jinja 模板覆盖（首页、404） |
| `assets/covers/` | 书目封面原图（当前未使用） |
| `scripts/` | 构建辅助脚本 |

## 待办

- [x] 首页相对路径与书单死链问题
- [x] 站点风格重做（亮色简约）
- [ ] CSAPP 第 2 章剩余小节
- [ ] A Tour of C++ 第 5~14 章
- [ ] CS61A 其余课程
