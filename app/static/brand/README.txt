# 品牌与外部图片资源目录
#
# 1) 商标 / Logo:
#    把 logo 文件命名为 logo.svg / logo.png / logo.jpg / logo.jpeg / logo.webp
#    放入本目录, 页面顶部导航栏会自动显示它 (没有则回退显示品牌文字"一亩通")。
#    优先级: svg > png > jpg > jpeg > webp。
#
# 2) 其他外部图片:
#    本目录也用于存放页面需要引用的其他外部图片资源, 通过
#    url_for('static', filename='brand/<文件名>') 引用。
#
# 这些图片随代码一起部署, 在 Vercel 上以只读静态资源提供, 无需对象存储。
