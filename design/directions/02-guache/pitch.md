# Guache

Uma aventura pintada à mão. O portfólio abre como a primeira página de um livro ilustrado: fim de tarde no alto de uma montanha, um inventor come uma maçã com o laptop no colo, um robozinho curioso espia, e um drone espera a vez dele. Você rola, o drone sobe, a noite cai em camadas de tinta e cada trabalho vira um planeta com jeito próprio.

É leve e brincalhão como a frase que você aprovou, "No momento, eu brinco com software.", sem virar desenho infantil. O menu parece o de um jogo: quatro opções enormes, uma pincelada vermelha na escolhida e um recorte de papel que entra do outro lado. Mandar mensagem fica a um toque do menu.

## Como seria feita
Uma mistura: quadros renderizados com antecedência e movidos pela rolagem, mais uma página comum por cima.

- **A cena (Studio).** O inventor, o robô, o drone e os planetas já existem em 3D, e um programa nosso transforma o 3D em pintura. O Studio anima esse 3D: ele se levanta, solta o drone, e a câmera sobe até o espaço. Sai uma sequência pintada, uma para o computador e outra para o celular, que avança e volta com a rolagem.
- **O maior risco.** As pinceladas não podem tremer de um quadro para o outro. O plano é prender a tinta aos objetos e pintar a 12 desenhos por segundo, como animação feita à mão. O primeiro passo é um teste curto do Studio, pedido em 27/12; o resto espera o seu ok nele.
- **Por que não 3D ao vivo.** Dá para fazer no navegador, mas a pincelada perderia qualidade e pesaria mais no celular. Só os planetas poderiam ganhar um giro ao vivo depois.
- **A página.** Textos, menu, planetas clicáveis e formulário são HTML, CSS e pouco JavaScript. Continuam nítidos e acessíveis.

Nesta prévia, a passagem entre os quadros é só um efeito simples: a próxima pintura desce sobre a anterior.

## Peso no celular
Estimativas, ainda sem medir em um aparelho:

- **Primeiro:** cerca de 0,35 MB (a pintura da montanha, letras e página). Já dá para ler e abrir o menu.
- **Depois, sem travar nada:** de 4 a 7 MB da sequência animada, em partes, conforme a pessoa rola.
- **Meta de fluidez:** rolagem e menu a 60 quadros por segundo; a pintura muda a 12 desenhos por segundo, de propósito.

As três pinturas paradas do celular somam 0,56 MB hoje (medido).

## Versão parada
São exatamente estes quatro quadros, com os mesmos textos, planetas e menu. Ela aparece para quem pede menos movimento, economiza dados, tem um celular fraco ou uma conexão lenta. Como a sequência não depende de WebGL, a falta dele não muda nada.

## O que é provisório
- **Textos:** todos são rascunho, menos "No momento, eu brinco com software."
- **Personagem:** é original e não tenta parecer com você. Fica como está, com bigode e tudo (sua escolha de 27/12).
- **Planetas:** Jarvis, Alvarás e Lab são os trabalhos já públicos. Os dois a lápis, "Em breve", só guardam lugar, e "Ver o trabalho" ainda não abre nada.
- **Redes:** "Rede 1" e "Rede 2" esperam a sua decisão.
- **Blog:** o lugar está reservado, sem página.
- **Formulário:** é uma demonstração e não envia nada.

## Paleta
Um clima só, sem versão clara e escura: a luz vem das pinturas. Verde-garrafa `#0D2227`, papel `#FBF1CF`, creme `#FFF3D6`, vermelho `#C4251F`, amarelo-cidra `#F0BC3C` e folha clara `#D6DDB6`.

## Fontes
Londrina Solid nos títulos e no menu: nasceu das letras pintadas nas ruas de São Paulo. Alegreya Sans nos textos pequenos. As duas são gratuitas, com licença aberta (OFL). Não há fonte monoespaçada, porque nada aqui é código.

## Assinatura
A pincelada vermelha que marca a escolha e o papel cortado à tesoura que responde a ela.
