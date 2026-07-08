# MarkdownViewer v4 演示文档

## Python 示例

```python
import numpy as np
import pandas as pd

# 数据加载
df = pd.read_csv("data.csv")
print(df.describe())
```

## JavaScript 示例

```javascript
const fetchData = async (url) => {
  const res = await fetch(url);
  const data = await res.json();
  return data.items.map(item => ({
    id: item.id,
    name: item.name,
  }));
};
```

## Bash 示例

```bash
# 安装依赖
pip install numpy pandas matplotlib

# 启动服务
python app.py --port 8080 --debug
```

## SQL 示例

```sql
SELECT 
    department,
    COUNT(*) AS emp_count,
    AVG(salary) AS avg_salary
FROM employees
WHERE hire_date >= '2024-01-01'
GROUP BY department
HAVING AVG(salary) > 50000
ORDER BY avg_salary DESC;
```

## JSON 示例

```json
{
  "name": "MarkdownViewer",
  "version": "4.0.0",
  "features": ["搜索", "大纲高亮", "代码块复制", "亮暗切换"],
  "theme": "奶油白"
}
```

---

## 数学公式（KaTeX）

行内公式：$E = mc^2$，勾股定理 $a^2 + b^2 = c^2$

块级公式：

$$
\sum_{i=0}^{n} x_i = \frac{1 - x^{n+1}}{1 - x}
$$

积分：

$$
\int_{-\infty}^{\infty} e^{-x^2} dx = \sqrt{\pi}
$$

矩阵：

$$
\begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}
$$

---

## Mermaid 流程图

```mermaid
graph TD
    A[开始] --> B{是否登录?}
    B -->|是| C[加载用户数据]
    B -->|否| D[跳转登录页]
    C --> E[显示主页]
    D --> F[输入账号密码]
    F --> B
```

时序图：

```mermaid
sequenceDiagram
    客户端->>服务器: 请求数据
    服务器-->>数据库: 查询
    数据库-->>服务器: 返回结果
    服务器-->>客户端: 响应 JSON
```

---

> 💡 打开此文件后，试着：
> - 查看数学公式是否渲染为真实符号
> - 查看流程图是否可视化
> - 悬停代码块查看"复制"按钮
> - 点击 ✏️ 进入编辑模式
> - 滚动查看进度条和大纲高亮
> - Ctrl+F 搜索关键词
