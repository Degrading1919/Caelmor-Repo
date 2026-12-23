# Lowmark trial host: the .NET 8 ASP.NET runtime, the published host and the
# files it serves. Build from the staged bundle: py tools/stage.py, then
# docker build -t lowmark .work/deploy
FROM mcr.microsoft.com/dotnet/aspnet:8.0
WORKDIR /srv
COPY . /srv
ENV TRIAL_RUN=local LOWMARK_BIND=0.0.0.0 LOWMARK_PORT=8080 LOWMARK_ROOT=/srv/CODE/Prototypes/Lowmark
# Checkpoints and the cookie secret live on a volume.
VOLUME /srv/CODE/Prototypes/Lowmark/.work/local
EXPOSE 8080
ENTRYPOINT ["dotnet", "/srv/CODE/Prototypes/Lowmark/bin/LowmarkHost.dll"]
