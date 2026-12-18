import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.rbac import PERMISSIONS, ROLES
from app.models import Permission, Role

logger = logging.getLogger(__name__)

def seed_rbac(db: Session) -> tuple[int, int, int]:
    """把权限目录和预置角色写进库里（幂等，可反复执行）"""
    created_permissions = 0
    # code_to_permission是一个查找表，它的key是权限code，value是
    # 对应的Permission对象，用途在下半段给角色分配权限时体现
    code_to_permission = {}

    for order, (code, name, group) in enumerate(PERMISSIONS):
        # Flask: Permission.query.filter_by(code=code).first()
        permission = db.scalars(select(Permission).where(Permission.code == code)).first()
        if permission is None:
            # code是唯一标识，必须有它才能创建对象
            permission = Permission(code=code)
            db.add(permission)
            created_permissions += 1
        # 而其他的这些变量放在if分支外，保证这个permission对象不管是
        # 新建还是已存在，都和目录里定义的一致
        permission.name = name
        permission.group = group
        permission.sort_order = order
        code_to_permission[code] = permission
    db.flush()


    created_roles = 0
    updated_roles = 0
    for order, spec in enumerate(ROLES):
        role = db.scalars(select(Role).where(Role.code == spec["code"])).first()
        if role is None:
            role = Role(code=spec["code"])
            db.add(role)
            created_roles += 1
        else:
            updated_roles += 1

        role.name = spec["name"]
        role.description = spec["description"]
        role.data_scope = spec["data_scope"]
        role.is_builtin = True
        role.sort_order = order

        # 在创建角色入库的时候，检查角色表里对应的权限是不是已经存在的权限
        wanted = spec["permissions"]
        # 这段纯 Python 检查原样保留：目录里写错权限码要当场报错
        unknown = [c for c in wanted if c not in code_to_permission]
        if unknown:
            raise ValueError(f"角色「{spec['name']}」引用了不存在的权限码：{unknown}")
        role.permissions = [code_to_permission[c] for c in wanted]

    db.commit()
    logger.info(
        "权限种子同步完成：新建权限 %s 个、新建角色 %s 个、更新角色 %s 个",
        created_permissions, created_roles, updated_roles,
    )
    return created_permissions, created_roles, updated_roles