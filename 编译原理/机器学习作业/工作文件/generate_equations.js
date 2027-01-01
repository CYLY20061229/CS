"use strict";

const fs = require("fs");
const path = require("path");
const sharp = require("sharp");
const { mathjax } = require("mathjax-full/js/mathjax.js");
const { TeX } = require("mathjax-full/js/input/tex.js");
const { SVG } = require("mathjax-full/js/output/svg.js");
const { liteAdaptor } = require("mathjax-full/js/adaptors/liteAdaptor.js");
const { RegisterHTMLHandler } = require("mathjax-full/js/handlers/html.js");
const { AllPackages } = require("mathjax-full/js/input/tex/AllPackages.js");

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
const tex = new TeX({ packages: AllPackages });
const output = new SVG({ fontCache: "local" });
const doc = mathjax.document("", { InputJax: tex, OutputJax: output });

const equations = {
  first_metrics: String.raw`\begin{aligned}\mathrm{Accuracy}&=\frac{40+130}{200}=0.85=85.00\%\\\mathrm{Precision}&=\frac{40}{40+10}=0.80=80.00\%\\\mathrm{Recall}&=\frac{40}{40+20}=0.6667=66.67\%\\F_1&=\frac{2\times0.80\times0.6667}{0.80+0.6667}=0.7273=72.73\%\end{aligned}`,
  first_cv: String.raw`\overline{\mathrm{MSE}}_{\mathrm{LR}}=\frac{2.0+2.2+1.8+2.1+1.9}{5}=2.00,\qquad \overline{\mathrm{MSE}}_{\mathrm{SVR}}=\frac{1.5+1.7+1.6+1.4+1.8}{5}=1.60`,
  first_ols: String.raw`\bar{x}=3,\quad \bar{y}=6.6,\quad w_1=\frac{\sum_i(x_i-\bar{x})(y_i-\bar{y})}{\sum_i(x_i-\bar{x})^2}=\frac{19}{10}=1.9,\quad w_0=\bar{y}-w_1\bar{x}=0.9`,
  first_model: String.raw`\hat{y}=0.9+1.9x`,
  first_ridge: String.raw`\min_{w_0,\boldsymbol{w}}\ \sum_{i=1}^{n}\left(y_i-w_0-\boldsymbol{x}_i^{\mathsf T}\boldsymbol{w}\right)^2+\lambda\sum_{j=1}^{p}w_j^2,\qquad \lambda\ge0`,
  first_bayes: String.raw`P(C_1\mid x)=\frac{0.3\times0.7}{0.3\times0.7+0.8\times0.3}=0.4667,\qquad P(C_2\mid x)=\frac{0.8\times0.3}{0.45}=0.5333`,
  second_ada_alpha: String.raw`\varepsilon_1=\frac{2}{5}=0.4,\qquad \alpha_1=\frac12\ln\frac{1-\varepsilon_1}{\varepsilon_1}=\frac12\ln\frac{0.6}{0.4}=0.2027`,
  second_ada_weights: String.raw`D_2(i)=\frac{D_1(i)\exp[-\alpha_1y_ih_1(x_i)]}{Z_1},\qquad D_2(A)=D_2(B)=D_2(D)=\frac16,\quad D_2(C)=D_2(E)=\frac14`,
  second_bag_formula: String.raw`\operatorname{Var}(\bar{T})=\sigma^2\left[\rho+\frac{1-\rho}{N}\right]`,
  second_bag_values: String.raw`N=30:\ 1.5\left(0.1+\frac{0.9}{30}\right)=0.1950,\qquad N=120:\ 1.5\left(0.1+\frac{0.9}{120}\right)=0.16125`,
  second_pca_cov: String.raw`\boldsymbol{\mu}=(3,2,5)^{\mathsf T},\qquad S=\begin{bmatrix}2.5&0&0\\0&0.10&0\\0&0&0.06\end{bmatrix}`,
  second_pca_eig: String.raw`\lambda_1=2.5,\ \boldsymbol{v}_1=(1,0,0)^{\mathsf T};\quad \lambda_2=0.10,\ \boldsymbol{v}_2=(0,1,0)^{\mathsf T};\quad \lambda_3=0.06,\ \boldsymbol{v}_3=(0,0,1)^{\mathsf T}`,
  second_pca_ratio: String.raw`r_1=\frac{2.5}{2.5+0.10+0.06}=0.93985\approx93.98\%,\qquad z_1=\boldsymbol{v}_1^{\mathsf T}(\boldsymbol{x}-\boldsymbol{\mu})=1`,
  second_mahal_inv: String.raw`S^{-1}=\begin{bmatrix}7/48&-1/16&-1/24\\-1/16&5/16&-1/8\\-1/24&-1/8&7/12\end{bmatrix},\qquad \boldsymbol{d}=\boldsymbol{x}_1-\boldsymbol{x}_2=(-3,1,-2)^{\mathsf T}`,
  second_mahal_dist: String.raw`d_M=\sqrt{\boldsymbol{d}^{\mathsf T}S^{-1}\boldsymbol{d}}=\sqrt{13/3}\approx2.0817,\qquad d_E=\sqrt{(-3)^2+1^2+(-2)^2}=\sqrt{14}\approx3.7417`,
  second_kmeans: String.raw`(\mu_1,\mu_2):(2,8)\longrightarrow(2,10)\longrightarrow(2,10)`,
  second_gmm_scores: String.raw`\pi_1\mathcal{N}(1\mid-1,1)=0.0161973,\qquad \pi_2\mathcal{N}(1\mid2,4)=0.1232229`,
  second_gmm_resp: String.raw`\gamma_1=\frac{0.0161973}{0.1394202}=0.11618,\qquad \gamma_2=0.88382,\qquad \frac{\gamma_1}{\gamma_2}=0.13145`,
};

function toSvg(latex) {
  const html = adaptor.outerHTML(doc.convert(latex, { display: true }));
  const a = html.indexOf("<svg");
  const b = html.indexOf("</svg>");
  let svg = html.slice(a, b + 6).replace(/<\?xml[^>]*>/g, "");
  if (!/xmlns="http:\/\/www\.w3\.org\/2000\/svg"/.test(svg)) {
    svg = svg.replace(/<svg /, '<svg xmlns="http://www.w3.org/2000/svg" ');
  }
  svg = svg.replace(/(width|height)="([0-9.]+)(ex|em)"/g, (_m, attr, num) => {
    return `${attr}="${Math.round(parseFloat(num) * 8.5)}px"`;
  });
  return svg.replace(/currentColor/g, "#000000");
}

async function main() {
  const outDir = process.argv[2];
  fs.mkdirSync(outDir, { recursive: true });
  for (const [name, latex] of Object.entries(equations)) {
    const svg = Buffer.from(toSvg(latex));
    await sharp(svg, { density: 300 }).png().toFile(path.join(outDir, `${name}.png`));
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
