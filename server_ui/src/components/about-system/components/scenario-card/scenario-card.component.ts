import { Component, input, output } from "@angular/core";
import { NzCardModule } from "ng-zorro-antd/card";
import { NzIconModule } from "ng-zorro-antd/icon";
import { ActivityStatusComponent } from "../activity-status/activity-status.component";
import { Scenario } from "../../../../types/scenario.type";


@Component({
    selector: 'scenario-card',
    templateUrl: './scenario-card.component.html',
    styleUrl: './scenario-card.component.scss',
    imports: [
        NzCardModule,
        NzIconModule,
        ActivityStatusComponent,
    ],
})
export class ScenarioCardComponent {

    public name = input.required<string>();
    public isActive = input.required<boolean>();
    public onStart = output<void>();
    public onEdit = output<void>();
    public onDelete = output<void>();

}
