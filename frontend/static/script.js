document.addEventListener('DOMContentLoaded', function() {
    // 处理光谱下载表单提交
    const spectrumForm = document.getElementById('spectrum-form');
    if (spectrumForm) {
        spectrumForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const ra = document.getElementById('ra').value;
            const dec = document.getElementById('dec').value;
            
            fetch('/api/spectrum', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ ra: ra, dec: dec })
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                alert('下载光谱时出错');
            });
        });
    }
    
    // 处理测光数据下载表单提交
    const photometryForm = document.getElementById('photometry-form');
    if (photometryForm) {
        photometryForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const ra = document.getElementById('ra2').value;
            const dec = document.getElementById('dec2').value;
            
            fetch('/api/photometry', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ ra: ra, dec: dec })
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                alert('下载测光数据时出错');
            });
        });
    }
    
    // 为其他按钮添加事件监听器
    const templateBtn = document.getElementById('template-btn');
    if (templateBtn) {
        templateBtn.addEventListener('click', function() {
            fetch('/api/template', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                alert('光谱模板制作时出错');
            });
        });
    }
    
    const lightcurveBtn = document.getElementById('lightcurve-btn');
    if (lightcurveBtn) {
        lightcurveBtn.addEventListener('click', function() {
            fetch('/api/lightcurve', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                alert('光变曲线处理时出错');
            });
        });
    }
    
    const rvBtn = document.getElementById('rv-btn');
    if (rvBtn) {
        rvBtn.addEventListener('click', function() {
            fetch('/api/rv', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                alert('视向速度计算时出错');
            });
        });
    }
    
    const mcmcBtn = document.getElementById('mcmc-btn');
    if (mcmcBtn) {
        mcmcBtn.addEventListener('click', function() {
            fetch('/api/mcmc', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                alert('光谱MCMC参数拟合时出错');
            });
        });
    }
    
    const unwindBtn = document.getElementById('unwind-btn');
    if (unwindBtn) {
        unwindBtn.addEventListener('click', function() {
            fetch('/api/unwind', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                alert('光谱解缠绕时出错');
            });
        });
    }
    
    const aiBtn = document.getElementById('ai-btn');
    if (aiBtn) {
        aiBtn.addEventListener('click', function() {
            fetch('/api/ai', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                alert('AI大模型分析时出错');
            });
        });
    }
});