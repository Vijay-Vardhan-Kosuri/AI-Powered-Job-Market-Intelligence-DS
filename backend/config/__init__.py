import pymysql

# Django 6.x checks mysqlclient >= 2.2.1; expose PyMySQL with compatible version metadata.
pymysql.version_info = (2, 2, 1, "final", 0)
pymysql.install_as_MySQLdb()
