import '@fontsource-variable/bricolage-grotesque/index.css'
import './styles.css'
import { App } from './app'
import { FaceFinder } from './face/finder'
import measures from './reading/measures.json'
import weights from './reading/reader.json'
import { EXAMPLES } from './sources/examples'
import { showTrust } from './view/trust'

showTrust(measures)
const app = new App(() => FaceFinder.open(), weights)
const [first] = EXAMPLES
if (first) void app.showExample(first)
