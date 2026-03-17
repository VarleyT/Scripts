import xml.etree.ElementTree as ET
import json
import os
import re

# ================= 配置区 =================
# Keil 安装路径
KEIL_PATH = r"D:/Software/keil" 
# 相对工作区根目录的项目文件路径
UVPROJX_PATH = "./prj/MainApp.uvprojx"
# 输出文件路径
OUTPUT_FILE = "./c_cpp_properties.json"
# ==========================================

def parse_uvprojx(rel_uvprojx_path):
    # 获取工作区根目录绝对路径
    workspace_root = os.getcwd() + "/../"
    abs_uvprojx_path = os.path.join(workspace_root, rel_uvprojx_path)
    prj_dir = os.path.dirname(abs_uvprojx_path)

    if not os.path.exists(abs_uvprojx_path):
        print(f"Error: {abs_uvprojx_path} not found.")
        return None

    tree = ET.parse(abs_uvprojx_path)
    root = tree.getroot()
    configs = []
    
    for target in root.findall(".//Target"):
        target_name = target.find("TargetName").text
        u_ac6 = target.find(".//uAC6").text
        is_ac6 = u_ac6 == "1"
        
        # 提取宏定义
        defines_raw = target.find(".//Cads/VariousControls/Define").text or ""
        defines = [d.strip() for d in re.split(r'[,\s]+', defines_raw) if d.strip()]
        defines = ["__CC_ARM", "__arm__", "__VSCODE_CPPTOOL__"] + defines
        
        # 提取并转换包含路径
        inc_paths_raw = target.find(".//Cads/VariousControls/IncludePath").text or ""
        raw_paths = [p.strip() for p in inc_paths_raw.split(';') if p.strip()]
        
        # formatted_inc_paths = ["${workspaceFolder}/**"]
        formatted_inc_paths = []
        
        for p in raw_paths:
            # 将 Keil 相对路径转换为绝对路径
            abs_p = os.path.normpath(os.path.join(prj_dir, p))
            # 转换为相对于工作区根目录的路径
            try:
                rel_to_workspace = os.path.relpath(abs_p, workspace_root).replace('\\', '/')
                formatted_inc_paths.append(f"${{workspaceFolder}}/{rel_to_workspace}")
            except ValueError:
                # 处理跨盘符情况
                formatted_inc_paths.append(abs_p.replace('\\', '/'))

        # 编译器路径
        comp_dir = "ARMCLANG" if is_ac6 else "ARMCC"
        compiler_exe = "armclang.exe" if is_ac6 else "armcc.exe"
        compiler_path = os.path.join(KEIL_PATH, "ARM", comp_dir, "bin", compiler_exe).replace('\\', '/')

        # 标准库路径
        formatted_inc_paths.append(os.path.join(KEIL_PATH, "ARM/ARMCC/include").replace('\\', '/'))
        formatted_inc_paths.append(os.path.join(KEIL_PATH, "ARM/ARMCLANG/include").replace('\\', '/'))

        configs.append({
            "name": target_name,
            "includePath": formatted_inc_paths,
            "defines": defines,
            "compilerPath": compiler_path,
            "cStandard": "c99",
            "cppStandard": "c++11",
            "intelliSenseMode": "windows-gcc-arm",
            "browse": {
                "path": ["${workspaceFolder}"],
                "limitSymbolsToIncludedHeaders": True,
                "databaseFilename": "${workspaceFolder}/.vscode/browse.vc.db"
            }
        })

    return {"configurations": configs, "version": 4}

def main():
    # 确保在工作区根目录运行
    data = parse_uvprojx(UVPROJX_PATH)
    if data:
        os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"Successfully generated {OUTPUT_FILE}")

if __name__ == "__main__":
    main()