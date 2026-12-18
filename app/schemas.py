# 管理前端传过来的数据
from datetime import datetime  # 记录当前时间
from typing import Optional  # 表示可选的 str | None，可以传字符串或者默认None 在添加描述那里用到
from pydantic import BaseModel, Field # pydantic接受并检查前端数据，BaseModel用来检查的，Field用来附加说明

# 1. 接收前端数据的“安检模板”
# 前端发 POST 请求时，只能传 title 和 description，不能传 id（id是数据库自动生成的）
class TaskCreate(BaseModel):
    title: str = Field(..., description="任务标题，不能为空")  # Field(...)， ... 是 Python 的特殊语法，代表“必填”
    description: Optional[str] = Field(default="", description="任务描述")

# 2. 返回给前端数据的“包装模板”
# 包含所有字段，告诉前端数据存好之后长这样
class TaskResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    completed_at: Optional[datetime]

    # 告诉 Pydantic：允许从数据库的对象（ORM）中直接读取数据
    model_config = {"from_attributes": True} # attributes:属性，Pydantic 默认只认字典，这里允许pydentic读取除字典以外的数据

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None