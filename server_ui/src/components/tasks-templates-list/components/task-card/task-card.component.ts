import { Component, inject, input, output } from "@angular/core";
import { NzCardModule } from "ng-zorro-antd/card";
import { NzIconModule } from "ng-zorro-antd/icon";
import { TaskModalService } from "../../../add-task-modal/add-task-modal.service";


@Component({
    selector: 'task-card',
    templateUrl: './task-card.component.html',
    styleUrl: './task-card.component.scss',
    imports: [
        NzCardModule,
        NzIconModule,
    ],
})
export class TaskCardComponent {
    public data = input<any>();
    public onEdit = output<void>();
    private taskModalService = inject(TaskModalService);

    public onEditHandler() {
        this.onEdit?.emit();
//         this.taskModalService.openEditModal([
// {label: 'Сделать скриншот', value: 'make_screenshot'}], this.data())
    }
}
