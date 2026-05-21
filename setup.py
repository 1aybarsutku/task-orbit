import os

folders = [
    "app",
    "app/api",
    "app/api/routes",
    "app/models",
    "app/schemas",
    "app/services",
    "app/repositories",
    "app/core",
]

files = [
    "app/main.py",
    "app/api/routes/auth.py",
    "app/api/routes/users.py",
    "app/api/routes/tenants.py",
    "app/api/routes/projects.py",
    "app/api/routes/tasks.py",
    "app/models/user.py",
    "app/models/tenant.py",
    "app/models/project.py",
    "app/models/task.py",
    "app/schemas/user.py",
    "app/schemas/auth.py",
    "app/schemas/project.py",
    "app/schemas/task.py",
    "app/services/auth_service.py",
    "app/services/project_service.py",
    "app/services/task_service.py",
    "app/repositories/user_repo.py",
    "app/repositories/project_repo.py",
    "app/repositories/task_repo.py",
    "app/core/security.py",
    "app/core/config.py",
    "app/core/database.py",
]

# klasörleri oluştur
for folder in folders:
    os.makedirs(folder, exist_ok=True)

# dosyaları oluştur
for file in files:
    if not os.path.exists(file):
        with open(file, "w") as f:
            f.write("")

# __init__ dosyaları
init_paths = [
    "app",
    "app/api",
    "app/api/routes",
    "app/models",
    "app/schemas",
    "app/services",
    "app/repositories",
    "app/core",
]

for path in init_paths:
    init_file = os.path.join(path, "__init__.py")
    with open(init_file, "w") as f:
        f.write("")

print("✅ Project structure created successfully!")