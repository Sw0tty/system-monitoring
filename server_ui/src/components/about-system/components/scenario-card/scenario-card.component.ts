import { Component, input, output } from "@angular/core";
import { NzCardModule } from "ng-zorro-antd/card";
import { NzIconModule } from "ng-zorro-antd/icon";
import { ActivityStatusComponent } from "../activity-status/activity-status.component";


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

    public data = input<any>();
    public onEdit = output<void>();

    public onEditHandler() {
        this.onEdit.emit(this.data());
    }

}
