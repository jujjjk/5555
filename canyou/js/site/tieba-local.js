var AriaSite = {};

AriaSite["selNav"] = [
    { "selector": "body #head, body .tbui_aside_float_bar", "content": "贴吧站点导航和入口区域，按tab键浏览" }
];

AriaSite["selInfoModel"] = [
    { "selector": "body .search_main, body .search_form", "content": "贴吧搜索和推荐入口区域" }
];

AriaSite["selService"] = [
    { "selector": "body .split_text, body .forum_info", "content": "贴吧服务和主题信息区域" }
];

AriaSite["selInteract"] = [
    { "selector": "body .poster_list, body .topic_list, body .recommend-item", "content": "贴吧互动内容区域，按tab键浏览" }
];

AriaSite["selNewsList"] = [
    { "selector": "body .card_title, body .forum_list, body .topic_list", "content": "贴吧主题和内容列表" }
];

AriaSite["selNewsBody"] = [
    { "selector": "body", "content": "贴吧页面主体内容，按tab键浏览" }
];

(function () {
    $("img").each(function (index) {
        if (!$(this).attr("alt")) {
            $(this).attr("alt", "贴吧页面图片" + (index + 1));
        }
    });
})();
