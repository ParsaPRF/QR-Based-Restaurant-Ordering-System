server {
    listen %ip%:%web_port%;
    server_name %domain_idn% %alias_idn%;
    include %home%/%user%/conf/web/%domain%/nginx.conf_*;
    location / { return 301 https://%domain_idn%$request_uri; }
}
