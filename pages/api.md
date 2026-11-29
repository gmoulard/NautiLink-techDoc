---
hide:
  - toc
---

# API du serveur

Description OpenAPI de l'API du serveur NautiLink, tirée de [`docs/api/openapi.yaml`](https://github.com/gmoulard/NautiLink/blob/main/docs/api/openapi.yaml). Fichier brut : [openapi.yaml](docs/api/openapi.yaml).

<div id="redoc"></div>
<script src="https://cdn.jsdelivr.net/npm/redoc@2.1.5/bundles/redoc.standalone.js"></script>
<script>
  Redoc.init(new URL("../docs/api/openapi.yaml", document.baseURI).href,
             { hideDownloadButton: false, expandResponses: "200,201" },
             document.getElementById("redoc"));
</script>
