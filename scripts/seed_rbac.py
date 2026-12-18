# 普通脚本，之前的Flask使用的是内置CLI-@cli.command('seed-rbac'
from app.db.session import SessionLocal
from app.services.rbac_seed import seed_rbac


def main():
    with SessionLocal() as db:
        p, r, u = seed_rbac(db)
    print(f"权限同步完成：新增权限 {p} 个，新建角色 {r} 个，更新角色 {u} 个")


if __name__ == "__main__":
    main()