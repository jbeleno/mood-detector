/** Free photos to try it without a camera. The reader did not learn from any of their authors. */

export interface Example {
  file: string
  about: string
  author: string
  licence: string
  page: string
  note?: string
}

const COMMONS = 'https://commons.wikimedia.org/wiki/File:'

export const EXAMPLES: Example[] = [
  {
    file: './examples/1862-risa.jpg',
    about: 'Hombre mayor que se ríe, en una foto publicada en 1862',
    author: 'Duchenne de Boulogne, Wellcome Collection',
    licence: 'CC BY 4.0',
    page: `${COMMONS}Experiments_in_physiology._Natural_laughter_Wellcome_L0040072.jpg`,
    note: 'Una risa de verdad, publicada en 1862.',
  },
  {
    file: './examples/1862-electricidad.jpg',
    about: 'El mismo hombre con electrodos en las mejillas',
    author: 'Duchenne de Boulogne, Wellcome Collection',
    licence: 'CC BY 4.0',
    page: `${COMMONS}Experiments_in_physiology._Facial_expressions;_False_laughter_Wellcome_L0040071.jpg`,
    note: 'La misma persona: aquí la risa la mueven los electrodos.',
  },
  {
    file: './examples/1862-reposo.jpg',
    about: 'El mismo hombre, serio',
    author: 'Duchenne de Boulogne, The Metropolitan Museum of Art',
    licence: 'CC0',
    page: `${COMMONS}Figure_3-_The_face_of_an_old_man..._photographed_in_repose._MET_DP304450.jpg`,
    note: 'La misma persona, en reposo.',
  },
  {
    file: './examples/1855-pierrot.jpg',
    about: 'Mimo vestido de Pierrot que se ríe, en una foto de hacia 1855',
    author: 'Nadar y Adrien Tournachon, The Metropolitan Museum of Art',
    licence: 'dominio público',
    page: `${COMMONS}Pierrot_Laughing_MET_DT1166.jpg`,
    note: 'Un mimo que posa la risa, hacia 1855.',
  },
  {
    file: './examples/grito.jpg',
    about: 'Mujer con el ceño fruncido que enseña los dientes',
    author: 'Lara604',
    licence: 'CC BY 2.0',
    page: `${COMMONS}Angry_woman.jpg`,
  },
  {
    file: './examples/1872-pena.jpg',
    about: 'Actor que levanta las cejas y baja la boca para fingir pena, en una lámina de 1872',
    author: 'lámina de «The Expression of the Emotions», de Charles Darwin',
    licence: 'dominio público',
    page: `${COMMONS}Expression_of_the_Emotions_Plate_II.png`,
    note: 'Un actor que finge pena, en un libro de Darwin de 1872.',
  },
  {
    file: './examples/retrato.jpg',
    about: 'Hombre con barba que mira a la cámara',
    author: 'Franck Vogel',
    licence: 'CC BY-SA 3.0',
    page: `${COMMONS}Franck_Vogel_Portrait.jpg`,
  },
]
