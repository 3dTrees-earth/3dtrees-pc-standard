# 3dtrees-pc-standard 1.3.0 (Python). The R implementation of 1.2.1 is kept in Dockerfile.r-1.2.1.
# PROJ data (proj.db + grids) are taken from the 1.2.1 image so CRS definitions and
# transformations stay the same as in 1.2.1 (PROJ 9.4.0, EPSG v11.004).
FROM ghcr.io/3dtrees-earth/3dtrees-pc-standard:1.2.1 AS projsrc

FROM python:3.12-slim
LABEL org.opencontainers.image.title="3dtrees-pc-standard" org.opencontainers.image.version="1.3.0"
RUN pip install --no-cache-dir numpy==2.1.3 lazrs==0.7.0 pyproj==3.7.0 shapely==2.0.6 pyshp==2.3.1
COPY --from=projsrc /usr/share/proj /opt/pc_standard/proj
COPY geodata /opt/pc_standard/geodata
COPY pc_standard /opt/pc_standard/pc_standard
ENV PYTHONPATH=/opt/pc_standard \
    PC_STANDARD_PROJ_DATA=/opt/pc_standard/proj \
    PC_STANDARD_GEODATA=/opt/pc_standard/geodata
# No ENTRYPOINT: Galaxy runs its job script with /bin/sh inside the container.
CMD ["python", "-m", "pc_standard", "--help"]
