import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);

// No ambiente da nuvem do Claude o Remotion não consegue baixar o navegador
// dele, então usa o Chromium que já vem instalado. No seu computador essa
// variável não existe e o Remotion baixa o navegador sozinho.
if (process.env.REMOTION_CHROME) {
  Config.setBrowserExecutable(process.env.REMOTION_CHROME);
}
