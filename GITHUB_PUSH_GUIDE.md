# GitHub 推送指南

如果你在使用 `github_push_commands.bat` 脚本时遇到问题，可以按照以下步骤手动推送。

## 方法一：使用脚本（推荐）

1. **编辑脚本**
   ```
   右键点击 github_push_commands.bat → 编辑
   ```
   
2. **修改用户名**
   ```batch
   将第9行：set GITHUB_USERNAME=YOUR_USERNAME
   改为：    set GITHUB_USERNAME=你的GitHub用户名
   ```

3. **保存并运行**
   ```
   双击运行 github_push_commands.bat
   ```

## 方法二：手动推送

### 步骤 1：在 GitHub 创建仓库

1. 访问 https://github.com/new
2. 填写信息：
   - **Repository name**: `AdobeLauncher`
   - **Description**: `A modern Adobe program launcher for Windows`
   - **Public** 或 **Private**（推荐 Public）
   - **不要勾选** "Add a README file"
   - **不要勾选** "Add .gitignore"
   - **不要勾选** "Choose a license"
3. 点击 **Create repository**

### 步骤 2：打开命令行

```batch
# 进入项目目录
cd E:\Code\projects\AdobeLauncher

# 确保在正确的目录
# 你应该能看到 main.py、README.md 等文件
```

### 步骤 3：初始化并提交

```bash
# 初始化 Git 仓库（如果还没有）
git init

# 添加所有文件
git add -A

# 提交
git commit -m "Initial commit: Adobe Launcher v1.0.0"

# 重命名分支为 main
git branch -M main
```

### 步骤 4：添加远程仓库

```bash
# 添加远程仓库（将 YOUR_USERNAME 替换为你的 GitHub 用户名）
git remote add origin https://github.com/YOUR_USERNAME/AdobeLauncher.git

# 验证
git remote -v
```

### 步骤 5：推送

```bash
# 推送到 GitHub
git push -u origin main
```

如果提示输入用户名和密码：
- **用户名**: 你的 GitHub 用户名
- **密码**: 你的 **Personal Access Token**（不是登录密码）

### 创建 Personal Access Token

1. 访问 https://github.com/settings/tokens
2. 点击 **Generate new token (classic)**
3. 填写信息：
   - **Note**: `Adobe Launcher Push`
   - **Expiration**: 选择过期时间（推荐 90 days）
   - **Scopes**: 勾选 `repo`（完整仓库访问权限）
4. 点击 **Generate token**
5. **立即复制生成的 token**（只显示一次）
6. 在推送时用这个 token 作为密码

## 常见问题

### 1. 推送时提示 "Authentication failed"

**原因**: GitHub 不再支持密码验证，需要使用 Personal Access Token

**解决**: 使用上面创建的 Personal Access Token 作为密码

### 2. 提示 "Repository not found"

**原因**: 仓库不存在或用户名错误

**解决**: 
- 检查仓库是否已在 GitHub 创建
- 确认用户名拼写正确
- 检查仓库名是否为 `AdobeLauncher`

### 3. 提示 "Permission denied"

**原因**: 没有权限推送

**解决**:
- 如果是私有仓库，确保你是仓库所有者
- 检查 Personal Access Token 是否有 `repo` 权限

### 4. 提示 "Updates were rejected"

**原因**: 远程仓库有本地没有的更改

**解决**:
```bash
# 先拉取远程更改
git pull origin main

# 解决冲突后再次推送
git push -u origin main
```

### 5. 中文显示乱码

在命令行中执行：
```batch
chcp 65001
```

## 验证推送成功

1. 访问 `https://github.com/你的用户名/AdobeLauncher`
2. 应该能看到所有文件
3. 点击 **Settings** → **Pages** 可以启用 GitHub Pages（可选）

## 创建 Release（发布版本）

1. 在 GitHub 仓库页面点击 **Releases**
2. 点击 **Create a new release**
3. 填写信息：
   - **Tag**: `v1.0.0`
   - **Title**: `Adobe Launcher v1.0.0`
   - **Description**: 复制 README 的功能介绍
4. 上传构建好的 `.exe` 文件
5. 点击 **Publish release**

## 获取帮助

如果仍有问题：
- 查看 GitHub 文档: https://docs.github.com/cn/get-started
- 搜索错误信息
- 在 GitHub 社区提问
