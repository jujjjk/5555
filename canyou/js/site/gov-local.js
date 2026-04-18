var AriaSite = {};

AriaSite["selNav"] = [
    { "selector": "body .header_toolbar, body .nav_bg, body .header", "content": "网站导航和顶部入口区域，按tab键浏览" }
];

AriaSite["selInfoModel"] = [
    { "selector": "body .gwy_home", "content": "国务院首页焦点信息区域" },
    { "selector": "body .index_fl", "content": "首页推荐和重要内容区域" }
];

AriaSite["selService"] = [
    { "selector": "body .service_section, body .footer_wrap", "content": "网站服务和底部信息区域" }
];

AriaSite["selInteract"] = [
    { "selector": "body .swiper-container, body .list_box, body .channel_box", "content": "网站交互内容区域，按tab键浏览" }
];

AriaSite["selNewsList"] = [
    { "selector": "body .list_box, body .news_box, body .index_left", "content": "新闻和政策列表区域" }
];

AriaSite["selNewsBody"] = [
    { "selector": "body", "content": "网站页面主体内容，按tab键浏览" }
];

(function () {
    $("img").each(function (index) {
        if (!$(this).attr("alt")) {
            $(this).attr("alt", "政府网站图片" + (index + 1));
        }
    });
})();
