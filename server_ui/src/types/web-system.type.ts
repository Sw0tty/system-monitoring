import { Scenario } from "./scenario.type";
import { UUID } from "./uuid.type";


export type WebSystemNew = {
    name: string;
    url: string;
    description: string | null;
}

export type WebSystem = WebSystemNew & {
    id: UUID;
    is_active_monitoring: boolean;
    scenarios: Scenario[]
}
