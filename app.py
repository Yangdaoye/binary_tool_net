from flask import Flask, request, jsonify, render_template
import os

# 配置Flask应用，指定模板和静态文件目录
app = Flask(__name__, 
            template_folder='frontend/templates', 
            static_folder='frontend/static')

# 确保数据目录存在
os.makedirs('data', exist_ok=True)

@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')

@app.route('/template')
def template_page():
    return render_template('template.html')

@app.route('/lightcurve')
def lightcurve_page():
    return render_template('lightcurve.html')

@app.route('/api/spectrum', methods=['POST'])
def download_spectrum():
    """根据坐标下载LAMOST光谱"""
    data = request.get_json()
    ra = data.get('ra')
    dec = data.get('dec')
    
    try:
        # 使用astroquery查询LAMOST光谱
        from astroquery.lamost import LAMOST
        from astropy.coordinates import SkyCoord
        import astropy.units as u
        
        # 设置LAMOST数据发布版本
        LAMOST.TIMEOUT = 60
        
        # 创建天体坐标对象
        coord = SkyCoord(ra=ra, dec=dec, unit=(u.hourangle, u.deg))
        
        # 查询LAMOST光谱数据
        # 注意：这里需要根据实际的LAMOST数据发布版本调整参数
        result = LAMOST.query_object(coord, radius=5*u.arcsec)
        
        if len(result) > 0:
            # 获取第一条记录的光谱文件URL
            spec_url = result[0]['specurl']
            
            # 下载光谱文件
            import requests
            response = requests.get(spec_url)
            
            if response.status_code == 200:
                # 保存光谱文件到data目录
                filename = f"spectrum_ra{ra}_dec{dec}.fits"
                filepath = os.path.join('data', filename)
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                return jsonify({'status': 'success', 'message': f'Spectrum downloaded successfully: {filename}'})
            else:
                return jsonify({'status': 'error', 'message': 'Failed to download spectrum file'})
        else:
            return jsonify({'status': 'error', 'message': 'No spectrum found for the given coordinates'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Error downloading spectrum: {str(e)}'})

@app.route('/api/photometry', methods=['POST'])
def download_photometry():
    """根据坐标下载测光数据"""
    data = request.get_json()
    ra = data.get('ra')
    dec = data.get('dec')
    
    try:
        # 使用astroquery查询测光数据
        from astroquery.vizier import Vizier
        from astropy.coordinates import SkyCoord
        import astropy.units as u
        
        # 创建天体坐标对象
        coord = SkyCoord(ra=ra, dec=dec, unit=(u.hourangle, u.deg))
        
        # 查询Vizier目录中的测光数据
        # 这里以查询USNO-B1.0星表为例
        v = Vizier(columns=['*', '+_r'], row_limit=-1)
        result = v.query_region(coord, radius=5*u.arcsec, catalog='I/284/out')
        
        if len(result) > 0 and len(result[0]) > 0:
            # 保存测光数据到data目录
            filename = f"photometry_ra{ra}_dec{dec}.csv"
            filepath = os.path.join('data', filename)
            result[0].write(filepath, format='csv', overwrite=True)
            
            return jsonify({'status': 'success', 'message': f'Photometry downloaded successfully: {filename}'})
        else:
            return jsonify({'status': 'error', 'message': 'No photometry data found for the given coordinates'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Error downloading photometry: {str(e)}'})

@app.route('/api/template', methods=['POST'])
def create_template():
    """制作光谱模板"""
    try:
        from services.template_service import TemplateService
        
        # 获取请求数据
        data = request.get_json()
        
        # 模板文件路径
        template_path = data.get('template_path', '/Users/daoye/Downloads/work/Model/mod_normB+nR_25000_01.fits')
        
        # 创建模板服务实例
        template_service = TemplateService(template_path)
        
        # 检查是否是双星光谱模板
        if data.get('binary', False):
            # 获取双星参数
            primary_params = data.get('primary_params', {})
            secondary_params = data.get('secondary_params', {})
            eta = data.get('eta', 0.5)
            resolution = data.get('resolution', 2000)
            
            # 主星参数
            teff_primary = primary_params.get('teff', 6000)
            logg_primary = primary_params.get('logg', 4.0)
            feh_primary = primary_params.get('feh', 0.0)
            vsini_primary = primary_params.get('vsini', 10.0)
            
            # 次星参数
            teff_secondary = secondary_params.get('teff', 5000)
            logg_secondary = secondary_params.get('logg', 4.5)
            feh_secondary = secondary_params.get('feh', 0.0)
            vsini_secondary = secondary_params.get('vsini', 5.0)
            
            # 创建双星光谱模板
            template_data = template_service.create_binary_template(
                teff_primary, logg_primary, feh_primary, vsini_primary,
                teff_secondary, logg_secondary, feh_secondary, vsini_secondary,
                eta, resolution)
        else:
            # 获取模板参数
            template_params = data.get('template_params', {})
            teff = template_params.get('teff', 5777)
            logg = template_params.get('logg', 4.44)
            feh = template_params.get('feh', 0.0)
            vsini = template_params.get('vsini', 2.0)
            resolution = template_params.get('resolution', 2000)
            
            # 创建单星光谱模板
            template_data = template_service.create_template(teff, logg, feh, vsini, resolution)
        
        return jsonify({
            'status': 'success', 
            'message': 'Spectral template created successfully',
            'data': template_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error', 
            'message': f'Error creating spectral template: {str(e)}'
        })

@app.route('/api/lightcurve', methods=['POST'])
def process_lightcurve():
    """处理光变曲线"""
    try:
        data = request.get_json()
        times = data.get('times', [])
        magnitudes = data.get('magnitudes', [])
        
        if not times or not magnitudes:
            return jsonify({'status': 'error', 'message': 'Missing times or magnitudes data'}), 400
        
        # 基本统计信息
        data_point_count = len(times)
        time_span = max(times) - min(times) if times else 0
        mean_magnitude = sum(magnitudes) / len(magnitudes) if magnitudes else 0
        magnitude_std = (sum((m - mean_magnitude) ** 2 for m in magnitudes) / len(magnitudes)) ** 0.5 if magnitudes else 0
        
        # 使用scipy.signal进行频率分析
        try:
            from scipy.signal import lombscargle
            import numpy as np
            
            # 准备数据
            times_np = np.array(times)
            magnitudes_np = np.array(magnitudes)
            
            # 移除均值
            magnitudes_detrended = magnitudes_np - np.mean(magnitudes_np)
            
            # 计算频率范围
            duration = times_np[-1] - times_np[0]
            freq_min = 1.0 / duration
            freq_max = len(times_np) / (2 * duration)
            frequencies = np.linspace(freq_min, freq_max, 1000)
            
            # 执行Lomb-Scargle变换
            power = lombscargle(times_np, magnitudes_detrended, frequencies)
            
            # 找到最大功率对应的频率
            max_power_idx = np.argmax(power)
            dominant_frequency = frequencies[max_power_idx]
            
            # 添加频率信息到返回结果
            frequency_info = {
                'dominant_frequency': float(dominant_frequency),
                'max_power': float(power[max_power_idx])
            }
        except Exception as e:
            frequency_info = {'error': str(e)}
        
        return jsonify({
            'status': 'success',
            'data_point_count': data_point_count,
            'time_span': time_span,
            'mean_magnitude': mean_magnitude,
            'magnitude_std': magnitude_std,
            'frequency_analysis': frequency_info,
            'message': 'Light curve processed successfully'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/rv', methods=['POST'])
def compute_rv():
    """计算视向速度"""
    # TODO: 实现视向速度计算逻辑
    return jsonify({'status': 'success', 'message': 'Radial velocity computation initiated'})

@app.route('/api/mcmc', methods=['POST'])
def mcmc_fitting():
    """光谱MCMC参数拟合"""
    try:
        # 获取请求数据
        data = request.get_json()
        spectrum_file = data.get('spectrum_file', '')
        
        # 检查光谱文件是否存在
        filepath = os.path.join('data', spectrum_file)
        if not os.path.exists(filepath):
            return jsonify({'status': 'error', 'message': f'Spectrum file not found: {spectrum_file}'})
        
        # 加载光谱数据
        from astropy.io import fits
        import numpy as np
        
        with fits.open(filepath) as hdul:
            # 假设光谱数据在第一个HDU中
            flux = hdul[0].data
            header = hdul[0].header
            
            # 获取波长信息（假设在CRVAL1, CDELT1, CRPIX1中）
            crval1 = header.get('CRVAL1', 0)
            cdelt1 = header.get('CDELT1', 1)
            crpix1 = header.get('CRPIX1', 1)
            
            # 计算波长数组
            wavelength = crval1 + (np.arange(len(flux)) + 1 - crpix1) * cdelt1
        
        # 定义模型函数（示例：高斯线型）
        def gaussian(x, amplitude, center, sigma):
            return amplitude * np.exp(-0.5 * ((x - center) / sigma) ** 2)
        
        # 定义似然函数
        def log_likelihood(theta, x, y, sigma_y):
            amplitude, center, sigma = theta
            model = gaussian(x, amplitude, center, sigma)
            return -0.5 * np.sum(((y - model) / sigma_y) ** 2)
        
        # 定义先验
        def log_prior(theta):
            amplitude, center, sigma = theta
            # 设置合理的参数范围
            if 0 < amplitude < np.max(flux) * 2 and \
               np.min(wavelength) < center < np.max(wavelength) and \
               0 < sigma < (np.max(wavelength) - np.min(wavelength)) / 2:
                return 0.0
            return -np.inf
        
        # 定义后验概率
        def log_probability(theta, x, y, sigma_y):
            lp = log_prior(theta)
            if not np.isfinite(lp):
                return -np.inf
            return lp + log_likelihood(theta, x, y, sigma_y)
        
        # 使用emcee进行MCMC拟合
        import emcee
        
        # 初始化参数
        initial = np.array([np.max(flux), np.mean(wavelength), (np.max(wavelength) - np.min(wavelength)) / 10])
        nwalkers, ndim = 32, 3
        pos = initial + 1e-4 * np.random.randn(nwalkers, ndim)
        
        # 假设误差为flux的10%
        sigma_y = np.abs(flux) * 0.1 + 1e-6
        
        # 运行MCMC
        sampler = emcee.EnsembleSampler(nwalkers, ndim, log_probability, args=(wavelength, flux, sigma_y))
        sampler.run_mcmc(pos, 1000, progress=True)
        
        # 获取结果
        samples = sampler.get_chain(discard=100, thin=10, flat=True)
        
        # 计算参数的中位数和 uncertainties
        from corner import quantile
        q50_amplitude, q16_amplitude, q84_amplitude = quantile(samples[:, 0], [0.5, 0.16, 0.84])
        q50_center, q16_center, q84_center = quantile(samples[:, 1], [0.5, 0.16, 0.84])
        q50_sigma, q16_sigma, q84_sigma = quantile(samples[:, 2], [0.5, 0.16, 0.84])
        
        # 保存结果
        result_data = {
            'amplitude': q50_amplitude,
            'amplitude_err_minus': q50_amplitude - q16_amplitude,
            'amplitude_err_plus': q84_amplitude - q50_amplitude,
            'center': q50_center,
            'center_err_minus': q50_center - q16_center,
            'center_err_plus': q84_center - q50_center,
            'sigma': q50_sigma,
            'sigma_err_minus': q50_sigma - q16_sigma,
            'sigma_err_plus': q84_sigma - q50_sigma
        }
        
        # 保存结果到文件
        result_filename = f"mcmc_result_{spectrum_file.split('.')[0]}.json"
        result_filepath = os.path.join('data', result_filename)
        import json
        with open(result_filepath, 'w') as f:
            json.dump(result_data, f)
        
        return jsonify({
            'status': 'success', 
            'message': f'MCMC fitting completed successfully. Results saved to {result_filename}',
            'result_file': result_filename
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Error in MCMC fitting: {str(e)}'})

@app.route('/api/unwind', methods=['POST'])
def unwind_spectra():
    """光谱解缠绕"""
    # TODO: 实现光谱解缠绕逻辑
    return jsonify({'status': 'success', 'message': 'Spectral unwinding initiated'})

@app.route('/api/ai', methods=['POST'])
def ai_analysis():
    """AI大模型分析"""
    # TODO: 实现AI大模型分析逻辑
    return jsonify({'status': 'success', 'message': 'AI analysis initiated'})

if __name__ == '__main__':
    app.run(debug=True)