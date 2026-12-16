/**
 * 谢伏特的个人网站 - 前端交互脚本
 */

// 生成首页像素星空
function initStarfield() {
    var field = document.getElementById('starfield');
    if (!field) return;

    var colors = ['#e8ecff', '#a5b4fc', '#38bdf8', '#c084fc', '#ffffff'];
    var count = window.innerWidth < 768 ? 60 : 130;
    var frag = document.createDocumentFragment();

    for (var i = 0; i < count; i++) {
        var star = document.createElement('span');
        star.className = 'star';
        var size = Math.random() < 0.14 ? 4 : (Math.random() < 0.5 ? 3 : 2);
        star.style.width = size + 'px';
        star.style.height = size + 'px';
        star.style.left = (Math.random() * 100).toFixed(2) + '%';
        star.style.top = (Math.random() * 100).toFixed(2) + '%';
        star.style.background = colors[Math.floor(Math.random() * colors.length)];
        star.style.animationDelay = (Math.random() * 4).toFixed(2) + 's';
        star.style.animationDuration = (3 + Math.random() * 4).toFixed(2) + 's';
        frag.appendChild(star);
    }
    field.appendChild(frag);
}

// 切换移动端导航
function toggleMobileNav() {
    var nav = document.getElementById('mobileNav');
    if (nav.style.display === 'flex') {
        nav.style.display = 'none';
    } else {
        nav.style.display = 'flex';
        nav.style.flexDirection = 'column';
    }
}

// 点击外部关闭移动端导航
document.addEventListener('click', function(e) {
    var nav = document.getElementById('mobileNav');
    var toggle = document.querySelector('.nav-toggle');
    if (nav && nav.style.display === 'flex' && !nav.contains(e.target) && !toggle.contains(e.target)) {
        nav.style.display = 'none';
    }
});

// 代码块一键复制（可选功能）
document.addEventListener('DOMContentLoaded', function() {
    initStarfield();

    var codeBlocks = document.querySelectorAll('.markdown-body pre');
    codeBlocks.forEach(function(block) {
        // 添加复制按钮
        var btn = document.createElement('button');
        btn.className = 'copy-btn';
        btn.textContent = '复制';
        btn.style.cssText = 'position:absolute;top:8px;right:8px;padding:4px 10px;' +
            'font-size:12px;color:#94a3b8;background:rgba(255,255,255,0.1);' +
            'border:1px solid #334155;border-radius:4px;cursor:pointer;opacity:0;' +
            'transition:opacity 0.2s;z-index:10;';

        block.style.position = 'relative';
        block.appendChild(btn);

        block.addEventListener('mouseenter', function() { btn.style.opacity = '1'; });
        block.addEventListener('mouseleave', function() { btn.style.opacity = '0'; });

        btn.addEventListener('click', function() {
            var code = block.querySelector('code');
            if (code) {
                navigator.clipboard.writeText(code.textContent).then(function() {
                    btn.textContent = '已复制';
                    setTimeout(function() { btn.textContent = '复制'; }, 2000);
                }).catch(function() {
                    btn.textContent = '复制失败';
                    setTimeout(function() { btn.textContent = '复制'; }, 2000);
                });
            }
        });
    });
});

// 返回顶部
window.addEventListener('scroll', function() {
    var scrolled = window.pageYOffset;
    if (scrolled > 600) {
        if (!document.getElementById('back-to-top')) {
            var btn = document.createElement('button');
            btn.id = 'back-to-top';
            btn.innerHTML = '&uarr;';
            btn.style.cssText = 'position:fixed;bottom:24px;right:24px;width:44px;' +
                'height:44px;border-radius:50%;border:none;cursor:pointer;' +
                'background:var(--primary);color:#fff;font-size:20px;' +
                'box-shadow:0 4px 12px rgba(0,0,0,0.15);z-index:50;' +
                'transition:opacity 0.3s,transform 0.3s;opacity:0;';
            btn.addEventListener('click', function() {
                window.scrollTo({ top: 0, behavior: 'smooth' });
            });
            document.body.appendChild(btn);
            requestAnimationFrame(function() { btn.style.opacity = '1'; });
        }
    } else {
        var btn = document.getElementById('back-to-top');
        if (btn) btn.remove();
    }
});
