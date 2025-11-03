import numpy as np
import os
import sys

# 添加LAMA模块路径
current_dir = os.path.dirname(os.path.abspath(__file__))
lama_path = os.path.join(current_dir, '..', '..', 'LAMA')
sys.path.append(lama_path)

try:
    import LAMA
except ImportError as e:
    print(f"无法导入LAMA模块: {e}")
    LAMA = None

class TemplateService:
    def __init__(self, template_path=None):
        """
        初始化模板服务
        :param template_path: 模板文件路径
        """
        self.template_path = template_path
        self.model = None
        if LAMA is not None:
            try:
                self.model = LAMA.mod(template_path) if template_path else None
            except Exception as e:
                print(f"初始化LAMA模型时出错: {e}")
    
    def create_template(self, teff=5777, logg=4.44, feh=0.0, vsini=2.0, resolution=2000):
        """
        创建光谱模板
        :param teff: 有效温度
        :param logg: 表面重力
        :param feh: 金属丰度
        :param vsini: 自转速度
        :param resolution: 光谱分辨率
        :return: 模板光谱数据
        """
        if LAMA is None:
            raise RuntimeError("LAMA模块不可用")
            
        if self.model is None:
            raise RuntimeError("未初始化LAMA模型")
            
        try:
            # 使用LAMA模块创建模板
            # 根据给定参数查找最接近的模板
            flux_b, flux_r = self.model.choose_mod(teff, logg, feh, vsini, resolution)
            
            # 获取波长数组（假设是标准的LAMOST波长范围）
            wavelength_b = np.linspace(3700, 5200, len(flux_b))  # 蓝臂
            wavelength_r = np.linspace(5200, 8900, len(flux_r))  # 红臂
            
            # 返回模板数据
            return {
                'wavelength_b': wavelength_b.tolist(),
                'flux_b': flux_b.tolist(),
                'wavelength_r': wavelength_r.tolist(),
                'flux_r': flux_r.tolist(),
                'parameters': {
                    'teff': teff,
                    'logg': logg,
                    'feh': feh,
                    'vsini': vsini,
                    'resolution': resolution
                }
            }
        except Exception as e:
            raise RuntimeError(f"创建光谱模板时出错: {str(e)}")
    
    def create_binary_template(self, teff_primary=6000, logg_primary=4.0, feh_primary=0.0, vsini_primary=10.0,
                              teff_secondary=5000, logg_secondary=4.5, feh_secondary=0.0, vsini_secondary=5.0,
                              eta=0.5, resolution=2000):
        """
        创建双星光谱模板
        :param teff_primary: 主星有效温度
        :param logg_primary: 主星表面重力
        :param feh_primary: 主星金属丰度
        :param vsini_primary: 主星自转速度
        :param teff_secondary: 次星有效温度
        :param logg_secondary: 次星表面重力
        :param feh_secondary: 次星金属丰度
        :param vsini_secondary: 次星自转速度
        :param eta: 次星相对于主星的流量比
        :param resolution: 光谱分辨率
        :return: 双星模板光谱数据
        """
        if LAMA is None:
            raise RuntimeError("LAMA模块不可用")
            
        if self.model is None:
            raise RuntimeError("未初始化LAMA模型")
            
        try:
            # 为主星创建模板
            flux_b_primary, flux_r_primary = self.model.choose_mod(
                teff_primary, logg_primary, feh_primary, vsini_primary, resolution)
            
            # 为次星创建模板
            flux_b_secondary, flux_r_secondary = self.model.choose_mod(
                teff_secondary, logg_secondary, feh_secondary, vsini_secondary, resolution)
            
            # 组合双星光谱（简单线性组合）
            flux_b_combined = flux_b_primary + eta * flux_b_secondary
            flux_r_combined = flux_r_primary + eta * flux_r_secondary
            
            # 获取波长数组
            wavelength_b = np.linspace(3700, 5200, len(flux_b_combined))  # 蓝臂
            wavelength_r = np.linspace(5200, 8900, len(flux_r_combined))  # 红臂
            
            # 返回双星模板数据
            return {
                'wavelength_b': wavelength_b.tolist(),
                'flux_b': flux_b_combined.tolist(),
                'wavelength_r': wavelength_r.tolist(),
                'flux_r': flux_r_combined.tolist(),
                'parameters': {
                    'primary': {
                        'teff': teff_primary,
                        'logg': logg_primary,
                        'feh': feh_primary,
                        'vsini': vsini_primary
                    },
                    'secondary': {
                        'teff': teff_secondary,
                        'logg': logg_secondary,
                        'feh': feh_secondary,
                        'vsini': vsini_secondary
                    },
                    'eta': eta,
                    'resolution': resolution
                }
            }
        except Exception as e:
            raise RuntimeError(f"创建双星光谱模板时出错: {str(e)}")