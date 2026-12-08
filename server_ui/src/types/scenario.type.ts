import { Flow } from "./flow.type";
import { UUID } from "./uuid.type"


export type Scenario = {
    id: UUID;
    name: string;
    description: string;
    flow: Flow;
}
