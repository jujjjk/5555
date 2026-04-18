var AriaSite = {};

AriaSite["selNav"] = [
    { "selector": "body .nav", "content": "网站主导航，按tab键浏览" },
    { "selector": "body #phone_head .phone_nav", "content": "网站导航，按tab键浏览" }
];

AriaSite["selInfoModel"] = [
    { "selector": "body #main_banner", "content": "首页轮播和焦点信息" },
    { "selector": "body .main1", "content": "首页主要信息展示区" }
];

AriaSite["selService"] = [
    { "selector": "body .dblj", "content": "快速链接和服务区域，按tab键浏览" },
    { "selector": "body .foot", "content": "网站底部信息" }
];

AriaSite["selInteract"] = [
    { "selector": "body .xwjj-b", "content": "新闻焦点交互区域" },
    { "selector": "body .special-container", "content": "专题专栏交互区域" }
];

AriaSite["selNewsList"] = [
    { "selector": "body .xwjj-b", "content": "新闻焦点列表" },
    { "selector": "body .dblj .isd", "content": "二级学院链接列表" },
    { "selector": "body .dblj .bm", "content": "职能部门链接列表" },
    { "selector": "body .dblj .cylj", "content": "常用链接列表" }
];

AriaSite["selNewsBody"] = [
    { "selector": "body .main", "content": "页面主体内容，按tab键浏览" },
    { "selector": "body .xg", "content": "页面下半部分内容，按tab键浏览" }
];

(function () {
    $("img").each(function (index) {
        if (!$(this).attr("alt")) {
            $(this).attr("alt", "页面图片" + (index + 1));
        }
    });
})();
