FROM php:8.1-apache

RUN apt-get update \
 && apt-get install -y --no-install-recommends libsqlite3-dev libonig-dev \
 && docker-php-ext-install pdo pdo_sqlite mbstring \
 && a2enmod rewrite \
 && rm -rf /var/lib/apt/lists/*

ENV APACHE_DOCUMENT_ROOT=/var/www/html/public
RUN sed -ri -e 's!/var/www/html!${APACHE_DOCUMENT_ROOT}!g' /etc/apache2/sites-available/*.conf

COPY . /var/www/html
RUN chown -R www-data:www-data /var/www/html/storage
